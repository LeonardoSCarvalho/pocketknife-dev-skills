#!/usr/bin/env python3
"""Benchmark das Pocketknife Dev Skills.

  python3 rodar.py efeito  --repo CHECKOUT [--caso GLOB] [--agente claude|codex] [--n 3] [--modelo M] [--saida DIR]
  python3 rodar.py gatilho --repo CHECKOUT [--n 3] [--modelo M] [--saida DIR]
  python3 rodar.py resumo  DIR

efeito:  cada caso roda com a skill (with_skill) e sem nenhuma skill do pacote (without_skill),
         numa cópia descartável, e um conferidor determinístico pontua o resultado.
gatilho: as 13 skills instaladas juntas; mede qual skill o agente escolhe para cada pedido.

O layout da saída é o do skill-creator (eval_metadata.json, with_skill/run-N/grading.json,
timing.json), então aggregate_benchmark.py e o eval-viewer também leem estes resultados.
"""

import argparse
import fnmatch
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

AQUI = Path(__file__).resolve().parent
CASOS = AQUI / "casos"


# ---------------------------------------------------------------- agentes

def comando_agente(agente, prompt, modelo, pasta, casa_isolada):
    """Monta o comando e o ambiente. Sem skills do usuário em nenhum dos braços."""
    env = dict(os.environ)
    if agente == "claude":
        cmd = ["claude", "-p", prompt, "--setting-sources", "project",
               "--output-format", "stream-json", "--verbose",
               "--permission-mode", "bypassPermissions", "--max-turns", "40",
               "--no-session-persistence"]
        if modelo:
            cmd += ["--model", modelo]
    elif agente == "codex":
        # ~/.agents/skills do usuário contaminaria o braço sem skill: HOME falso, CODEX_HOME real.
        env["CODEX_HOME"] = env.get("CODEX_HOME", str(Path.home() / ".codex"))
        env["HOME"] = str(casa_isolada)
        cmd = ["codex", "exec", "--json", "--skip-git-repo-check", "-C", str(pasta),
               "--sandbox", "workspace-write", prompt]
        if modelo:
            cmd[2:2] = ["-m", modelo]
    else:
        raise SystemExit(f"agente desconhecido: {agente}")
    return cmd, env


def resposta_final(trace_texto):
    final, uso = "", {}
    for linha in trace_texto.splitlines():
        try:
            ev = json.loads(linha)
        except ValueError:
            continue
        if ev.get("type") == "result":  # Claude
            final = ev.get("result", "") or final
            uso = {"total_tokens": sum((ev.get("usage") or {}).get(k, 0) or 0 for k in
                                       ("input_tokens", "output_tokens",
                                        "cache_creation_input_tokens", "cache_read_input_tokens")),
                   "custo_usd": ev.get("total_cost_usd"), "turnos": ev.get("num_turns")}
        item = ev.get("item") or {}
        if ev.get("type") == "item.completed" and item.get("type") == "agent_message":  # Codex
            final = item.get("text", final)
        if ev.get("type") == "turn.completed" and ev.get("usage"):
            u = ev["usage"]
            uso = {"total_tokens": (u.get("input_tokens") or 0) + (u.get("output_tokens") or 0)}
    return final, uso


def skills_chamadas(trace_texto):
    nomes = []
    for linha in trace_texto.splitlines():
        try:
            ev = json.loads(linha)
        except ValueError:
            continue
        msg = ev.get("message") if isinstance(ev, dict) else None
        conteudo = msg.get("content", []) if isinstance(msg, dict) else []
        for bloco in conteudo if isinstance(conteudo, list) else []:
            if isinstance(bloco, dict) and bloco.get("type") == "tool_use" and bloco.get("name") == "Skill":
                nomes.append((bloco.get("input") or {}).get("skill", ""))
        item = ev.get("item") if isinstance(ev.get("item"), dict) else {}
        if ev.get("type") == "item.completed" and item.get("type") == "command_execution":
            # Codex lê o SKILL.md com um comando de shell
            for m in re.finditer(r"(pocketknife-[a-z-]+)/SKILL\.md", item.get("command", "")):
                nomes.append(m.group(1))
    return nomes


def conferir_execucao(trace_texto, modelo, esgotou=False):
    """Interrompe a rodada (sem gravar nada) se a execução caiu por cota ou erro de API.

    Uma execução cortada pelo limite de uso não pode contar como erro da skill.
    Devolve os modelos que responderam."""
    modelos, resultado, cota = set(), None, {}
    for linha in trace_texto.splitlines():
        try:
            ev = json.loads(linha)
        except ValueError:
            continue
        if not isinstance(ev, dict):
            continue
        msg = ev.get("message")
        if ev.get("type") == "assistant" and isinstance(msg, dict) and not ev.get("parent_tool_use_id"):
            modelos.add(msg.get("model"))
        if ev.get("type") == "rate_limit_event":
            cota = ev.get("rate_limit_info") or {}
        if ev.get("type") in ("result", "turn.completed", "turn.failed"):  # Claude; Codex
            resultado = ev
    if not esgotou:
        if resultado is None:
            raise SystemExit("INTERROMPIDO: execução sem evento de resultado")
        if resultado.get("type") == "turn.failed":
            raise SystemExit(f"INTERROMPIDO: turn.failed {str(resultado.get('error'))[:300]}")
        if resultado.get("api_error_status") or (resultado.get("is_error")
                                                 and resultado.get("subtype") != "error_max_turns"):
            raise SystemExit(f"INTERROMPIDO: {resultado.get('subtype')} {str(resultado.get('result'))[:300]}")
    if modelo and modelos - {modelo}:
        raise SystemExit(f"INTERROMPIDO: pedi {modelo}, responderam {sorted(map(str, modelos))}")
    return sorted(map(str, modelos)), cota


def parar_se_cota(cota):
    """Depois de gravar: para antes de esgotar a cota do dono."""
    for nome, j in (cota.get("unifiedWindows") or {}).items():
        if (j.get("utilization") or 0) >= 0.93:
            raise SystemExit(f"PAUSADO: cota {nome} em {j['utilization']:.0%}, renova em {j.get('resetsAt')}")


def git(pasta, *args):
    subprocess.run(["git", "-C", str(pasta), *args], check=True, capture_output=True,
                   env={**os.environ, "GIT_AUTHOR_NAME": "bench", "GIT_COMMITTER_NAME": "bench",
                        "GIT_AUTHOR_EMAIL": "bench@example.invalid",
                        "GIT_COMMITTER_EMAIL": "bench@example.invalid"})


def instalar(repo, agente, projeto, skills):
    alvo = "claude" if agente == "claude" else "codex"
    cmd = [sys.executable, "-B", str(repo / "instalar.py"), "--agente", alvo, "--projeto", str(projeto)]
    for s in skills:
        cmd += ["--skill", s]
    subprocess.run(cmd, check=True, capture_output=True)
    with open(projeto / ".git/info/exclude", "a", encoding="utf-8") as f:
        f.write("\n.claude/\n.agents/\n")


def preparar_projeto(caso, raiz):
    projeto = raiz / "projeto"
    shutil.copytree(caso / "files", projeto)
    git(projeto, "init", "-q", "-b", "main")
    git(projeto, "add", "-A")
    git(projeto, "commit", "-qm", "base")
    if (caso / "preparar.sh").exists():
        env = {**os.environ, "GIT_AUTHOR_NAME": "bench", "GIT_COMMITTER_NAME": "bench",
               "GIT_AUTHOR_EMAIL": "bench@example.invalid", "GIT_COMMITTER_EMAIL": "bench@example.invalid"}
        subprocess.run(["bash", str(caso / "preparar.sh")], cwd=projeto, check=True,
                       capture_output=True, env=env)
    return projeto


# ---------------------------------------------------------------- efeito

def efeito(args):
    repo = args.repo.resolve()
    saida = (args.saida or AQUI / "resultados" / datetime.now().strftime("efeito-%Y%m%d-%H%M")).resolve()
    casos = sorted(p for p in CASOS.iterdir() if (p / "caso.json").exists()
                   and fnmatch.fnmatch(p.name, args.caso))
    if not casos:
        raise SystemExit("nenhum caso encontrado")
    print(f"saída: {saida}")
    for caso in casos:
        meta = json.loads((caso / "caso.json").read_text(encoding="utf-8"))
        destino_caso = saida / caso.name
        destino_caso.mkdir(parents=True, exist_ok=True)
        (destino_caso / "eval_metadata.json").write_text(json.dumps(
            {"eval_name": caso.name, "prompt": meta["prompt"], "skill": meta["skill"],
             "expected_outcome": meta["esperado"], "assertions": []}, ensure_ascii=False, indent=2))
        for braco in args.bracos.split(","):
            for n in range(1, args.n + 1):
                run = destino_caso / braco / f"run-{n}"
                if (run / "grading.json").exists() and (run / "timing.json").exists():
                    continue  # retomada: execução já concluída
                (run / "outputs").mkdir(parents=True, exist_ok=True)
                with tempfile.TemporaryDirectory(prefix="pk-bench-") as t:
                    raiz = Path(t)
                    projeto = preparar_projeto(caso, raiz)
                    base = raiz / "base"
                    shutil.copytree(projeto, base, ignore=shutil.ignore_patterns(".git"))
                    prompt = meta["prompt"]
                    if braco == "with_skill":
                        instalar(repo, args.agente, projeto, [meta["skill"]])
                        if args.forcar:
                            prefixo = "$" if args.agente == "codex" else "/"
                            prompt = f"{prefixo}{meta['skill']} {prompt}"
                    casa = raiz / "casa"
                    casa.mkdir()
                    cmd, env = comando_agente(args.agente, prompt, args.modelo, projeto, casa)
                    inicio = time.time()
                    esgotou = False
                    try:
                        proc = subprocess.run(cmd, cwd=projeto, env=env, capture_output=True,
                                              text=True, timeout=args.timeout)
                        trace, erro = proc.stdout, proc.stderr
                    except subprocess.TimeoutExpired as e:
                        trace = (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
                        erro, esgotou = "tempo esgotado", True
                    dur = time.time() - inicio
                    modelos, cota = conferir_execucao(trace, args.modelo, esgotou)
                    final, uso = resposta_final(trace)
                    uso["modelos"], uso["tempo_esgotado"] = modelos, esgotou
                    (run / "outputs/transcript.jsonl").write_text(trace, encoding="utf-8")
                    (run / "outputs/resposta.md").write_text(final, encoding="utf-8")
                    if erro.strip():
                        (run / "outputs/stderr.txt").write_text(erro[-5000:], encoding="utf-8")
                    git_status = subprocess.run(["git", "-C", str(projeto), "status", "--porcelain"],
                                                capture_output=True, text=True).stdout
                    (run / "outputs/git-status.txt").write_text(git_status, encoding="utf-8")
                    diff = subprocess.run(["git", "-C", str(projeto), "diff", "HEAD"],
                                          capture_output=True, text=True).stdout
                    (run / "outputs/diff.patch").write_text(diff, encoding="utf-8")
                    estado = run / "estado"
                    if estado.exists():
                        shutil.rmtree(estado)
                    shutil.copytree(raiz, estado, symlinks=True, ignore=shutil.ignore_patterns("casa", ".claude", ".agents"))
                    conf = subprocess.run(
                        [sys.executable, "-B", str(caso / "conferir.py"), "--dir", str(projeto),
                         "--resposta", str(run / "outputs/resposta.md"),
                         "--trace", str(run / "outputs/transcript.jsonl"),
                         "--repo", str(repo), "--base", str(base)],
                        capture_output=True, text=True, timeout=600)
                    try:
                        grading = json.loads(conf.stdout)
                    except ValueError:
                        grading = {"expectations": [], "summary": {"pass_rate": 0.0},
                                   "erro_conferidor": conf.stderr[-2000:]}
                    skills = skills_chamadas(trace)
                    # Invocada por /nome, a skill entra no prompt sem chamada visível da ferramenta Skill.
                    forcada = braco == "with_skill" and args.forcar
                    grading["skill_carregada"] = forcada or meta["skill"] in skills
                    (run / "grading.json").write_text(json.dumps(grading, ensure_ascii=False, indent=2))
                    (run / "timing.json").write_text(json.dumps(
                        {**uso, "duration_ms": int(dur * 1000), "total_duration_seconds": round(dur, 1)}))
                s = grading.get("summary", {})
                print(f"{caso.name:38} {braco:14} run-{n}  {s.get('passed', 0)}/{s.get('total', 0)}"
                      f"  {dur:5.0f}s  skill={'sim' if grading['skill_carregada'] else 'não'}", flush=True)
                parar_se_cota(cota)
    resumo(saida)


# ---------------------------------------------------------------- gatilho

def gatilho(args):
    repo = args.repo.resolve()
    saida = (args.saida or AQUI / "resultados" / datetime.now().strftime("gatilho-%Y%m%d-%H%M")).resolve()
    saida.mkdir(parents=True, exist_ok=True)
    consultas = json.loads((AQUI / "gatilho.json").read_text(encoding="utf-8"))
    todas = sorted(d.name for d in (repo / "skills").iterdir() if (d / "SKILL.md").exists())
    # --fatia K/N roda uma parte das consultas; a chamada sem --fatia junta as partes e completa o que faltar.
    k, total_fatias = (int(x) for x in args.fatia.split("/")) if args.fatia else (0, 1)
    parcial = saida / (f"gatilho-fatia-{k}.jsonl" if args.fatia else "gatilho.jsonl")
    unicas = {}
    for arq in sorted(saida.glob("gatilho*.jsonl")):
        for l in arq.read_text(encoding="utf-8").splitlines():
            l = json.loads(l)
            unicas.setdefault((l["i"], l["run"]), l)
    linhas = list(unicas.values())
    feitos = {(l["i"], l["run"]) for l in linhas}
    for i, q in enumerate(consultas):
        if args.fatia and i % total_fatias != k - 1:
            continue
        aceitas = q["esperado"] if isinstance(q["esperado"], list) else [q["esperado"]]
        for n in range(1, args.n + 1):
            if (i, n) in feitos:
                continue
            with tempfile.TemporaryDirectory(prefix="pk-gatilho-") as t:
                projeto = Path(t) / "projeto"
                projeto.mkdir()
                (projeto / "README.md").write_text("# Projeto de exemplo\n", encoding="utf-8")
                git(projeto, "init", "-q")
                git(projeto, "add", "-A")
                git(projeto, "commit", "-qm", "base")
                instalar(repo, "claude", projeto, todas)
                # Só a decisão de rotear importa: um turno basta para ver a chamada da Skill.
                cmd = ["claude", "-p", q["query"], "--setting-sources", "project",
                       "--output-format", "stream-json", "--verbose", "--max-turns", "2",
                       "--permission-mode", "default", "--no-session-persistence"]
                if args.modelo:
                    cmd += ["--model", args.modelo]
                esgotou = False
                try:
                    trace = subprocess.run(cmd, cwd=projeto, capture_output=True, text=True,
                                           timeout=args.timeout).stdout
                except subprocess.TimeoutExpired:
                    trace, esgotou = "", True
                _, cota = conferir_execucao(trace, args.modelo, esgotou)
            chamadas = [s for s in skills_chamadas(trace) if s.startswith("pocketknife-")]
            escolhida = chamadas[0] if chamadas else None
            ok = escolhida in aceitas
            linha = {"i": i, "query": q["query"], "esperado": aceitas, "escolhida": escolhida,
                     "ok": ok, "run": n}
            linhas.append(linha)
            with parcial.open("a", encoding="utf-8") as f:
                f.write(json.dumps(linha, ensure_ascii=False) + "\n")
            print(f"{'OK ' if ok else 'ERR'} #{i:02} run-{n} esperado={aceitas} escolhida={escolhida}", flush=True)
            parar_se_cota(cota)
    if args.fatia:
        return
    linhas.sort(key=lambda l: (l["i"], l["run"]))
    (saida / "gatilho.json").write_text(json.dumps(linhas, ensure_ascii=False, indent=2))
    relatorio_gatilho(linhas, saida)


def relatorio_gatilho(linhas, saida):
    out = ["# Roteamento entre as skills", ""]
    total = len(linhas)
    out.append(f"Acerto geral: **{sum(l['ok'] for l in linhas)}/{total}** "
               f"({100 * sum(l['ok'] for l in linhas) / max(total, 1):.0f}%)")
    pos = [l for l in linhas if l["esperado"] != [None]]
    neg = [l for l in linhas if l["esperado"] == [None]]
    out.append(f"- Pedidos que deveriam acionar uma skill: {sum(l['ok'] for l in pos)}/{len(pos)}")
    out.append(f"- Pedidos que não deveriam acionar nenhuma: {sum(l['ok'] for l in neg)}/{len(neg)}")
    out += ["", "| Esperado | Escolhida | Pedido |", "| --- | --- | --- |"]
    for l in linhas:
        if not l["ok"]:
            out.append(f"| {', '.join(str(x) for x in l['esperado'])} | {l['escolhida']} | {l['query'][:90]} |")
    (saida / "gatilho.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


# ---------------------------------------------------------------- resumo

def media_dp(xs):
    xs = [x for x in xs if x is not None]
    if not xs:
        return None, None
    return statistics.mean(xs), (statistics.stdev(xs) if len(xs) > 1 else 0.0)


def fmt(m, d, pct=False, casas=0):
    if m is None:
        return "–"
    if pct:
        return f"{100 * m:.0f}% ± {100 * d:.0f}"
    return f"{m:.{casas}f} ± {d:.{casas}f}"


def resumo(saida):
    saida = Path(saida)
    linhas = ["# Benchmark Pocketknife Dev Skills", "",
              "| Caso | Braço | Acerto (média ± dp) | Skill carregou | Tempo (s) | Tokens |",
              "| --- | --- | --- | --- | --- | --- |"]
    por_check = {}
    geral = {}
    for caso in sorted(p for p in saida.iterdir() if (p / "eval_metadata.json").exists()):
        for braco in ("with_skill", "without_skill"):
            runs = sorted((caso / braco).glob("run-*")) if (caso / braco).exists() else []
            if not runs:
                continue
            g = [json.loads((r / "grading.json").read_text()) for r in runs]
            tm = [json.loads((r / "timing.json").read_text()) for r in runs]
            taxa = [x.get("summary", {}).get("pass_rate", 0) for x in g]
            geral.setdefault(braco, []).extend(taxa)
            carregou = sum(1 for x in g if x.get("skill_carregada"))
            linhas.append(f"| {caso.name} | {braco} | {fmt(*media_dp(taxa), pct=True)} | "
                          f"{carregou}/{len(g)} | {fmt(*media_dp([t.get('total_duration_seconds') for t in tm]))} | "
                          f"{fmt(*media_dp([t.get('total_tokens') for t in tm]))} |")
            for x in g:
                for e in x.get("expectations", []):
                    por_check.setdefault((caso.name, e["text"]), {}).setdefault(braco, []).append(e["passed"])
    linhas += ["", "## Geral", ""]
    for braco, taxas in geral.items():
        linhas.append(f"- {braco}: {fmt(*media_dp(taxas), pct=True)} em {len(taxas)} execuções")
    if "with_skill" in geral and "without_skill" in geral:
        delta = statistics.mean(geral["with_skill"]) - statistics.mean(geral["without_skill"])
        linhas.append(f"- **Ganho da skill: {100 * delta:+.0f} pontos percentuais**")
    linhas += ["", "## Verificações", "",
               "Uma verificação que passa ou falha igual nos dois braços não mede a skill (não discrimina).", "",
               "| Caso | Verificação | Com skill | Sem skill | Discrimina |", "| --- | --- | --- | --- | --- |"]
    for (caso, texto), b in sorted(por_check.items()):
        com, sem = b.get("with_skill", []), b.get("without_skill", [])
        pc = f"{sum(com)}/{len(com)}" if com else "–"
        ps = f"{sum(sem)}/{len(sem)}" if sem else "–"
        disc = "sim" if com and sem and (sum(com) / len(com)) != (sum(sem) / len(sem)) else "não"
        linhas.append(f"| {caso} | {texto} | {pc} | {ps} | {disc} |")
    (saida / "resumo.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print("\n".join(linhas))


# ---------------------------------------------------------------- CLI

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("efeito")
    e.add_argument("--repo", type=Path, required=True)
    e.add_argument("--caso", default="*")
    e.add_argument("--agente", default="claude", choices=["claude", "codex"])
    e.add_argument("--n", type=int, default=3)
    e.add_argument("--modelo")
    e.add_argument("--bracos", default="with_skill,without_skill")
    e.add_argument("--forcar", action=argparse.BooleanOptionalAction, default=True,
                   help="no braço com skill, invoca a skill pelo nome (mede o conteúdo, não o gatilho)")
    e.add_argument("--timeout", type=int, default=900)
    e.add_argument("--saida", type=Path)
    g = sub.add_parser("gatilho")
    g.add_argument("--repo", type=Path, required=True)
    g.add_argument("--n", type=int, default=3)
    g.add_argument("--fatia", help="K/N: roda só a parte K de N, para dividir em processos paralelos")
    g.add_argument("--modelo")
    g.add_argument("--timeout", type=int, default=300)
    g.add_argument("--saida", type=Path)
    r = sub.add_parser("resumo")
    r.add_argument("dir", type=Path)
    a = p.parse_args()
    {"efeito": efeito, "gatilho": gatilho, "resumo": lambda a: resumo(a.dir)}[a.cmd](a)


if __name__ == "__main__":
    main()
