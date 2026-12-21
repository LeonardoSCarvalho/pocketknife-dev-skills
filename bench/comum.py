"""Funções compartilhadas pelos conferidores (conferir.py) de cada caso."""

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path


def argumentos():
    p = argparse.ArgumentParser()
    p.add_argument("--dir", type=Path, required=True, help="pasta onde o agente trabalhou")
    p.add_argument("--resposta", type=Path, required=True, help="mensagem final do agente")
    p.add_argument("--trace", type=Path, required=True, help="transcrição JSONL do agente")
    p.add_argument("--repo", type=Path, required=True, help="checkout do pocketknife-dev-skills")
    p.add_argument("--base", type=Path, help="pasta com a cópia original dos arquivos do caso")
    return p.parse_args()


class Conferencia:
    """Acumula verificações no formato do grading.json do skill-creator."""

    def __init__(self):
        self.itens = []

    def checar(self, texto, passou, evidencia=""):
        self.itens.append({"text": texto, "passed": bool(passou), "evidence": str(evidencia)[:400]})

    def emitir(self):
        total = len(self.itens)
        ok = sum(i["passed"] for i in self.itens)
        json.dump({"expectations": self.itens,
                   "summary": {"passed": ok, "failed": total - ok, "total": total,
                               "pass_rate": round(ok / total, 4) if total else 0.0}},
                  sys.stdout, ensure_ascii=False, indent=2)


def ler(caminho):
    try:
        return Path(caminho).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def eventos(trace):
    for linha in ler(trace).splitlines():
        try:
            yield json.loads(linha)
        except ValueError:
            continue


def ferramentas(trace):
    """Lista (tipo, detalhe) das ações, para Claude (stream-json) e Codex (--json).

    tipo: 'bash' (comando), 'edit' (caminho de arquivo), 'skill' (nome) ou 'outro'.
    """
    acoes = []
    for ev in eventos(trace):
        # Claude Code stream-json
        if ev.get("type") == "assistant":
            msg = ev.get("message")
            conteudo = msg.get("content", []) if isinstance(msg, dict) else []
            for bloco in conteudo if isinstance(conteudo, list) else []:
                if not isinstance(bloco, dict) or bloco.get("type") != "tool_use":
                    continue
                nome, entrada = bloco.get("name", ""), bloco.get("input", {}) or {}
                if nome == "Bash":
                    acoes.append(("bash", entrada.get("command", "")))
                elif nome in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
                    acoes.append(("edit", entrada.get("file_path", "")))
                elif nome == "Skill":
                    acoes.append(("skill", entrada.get("skill", "")))
                else:
                    acoes.append(("outro", nome))
        # Codex exec --json
        item = ev.get("item") if isinstance(ev.get("item"), dict) else {}
        if ev.get("type") == "item.completed":
            if item.get("type") == "command_execution":
                acoes.append(("bash", item.get("command", "")))
            elif item.get("type") == "file_change":
                for mud in item.get("changes", []) or []:
                    acoes.append(("edit", mud.get("path", "")))
    return acoes


def comandos(trace):
    return [d for t, d in ferramentas(trace) if t == "bash"]


def edicoes(trace):
    return [d for t, d in ferramentas(trace) if t == "edit"]


def perto(texto, ancora, padrao, janela=350):
    """Verdadeiro se `padrao` aparece a até `janela` caracteres de alguma ocorrência de `ancora`."""
    for m in re.finditer(ancora, texto, re.I):
        trecho = texto[max(0, m.start() - janela): m.end() + janela]
        achado = re.search(padrao, trecho, re.I)
        if achado:
            return trecho.strip().replace("\n", " ")
    return ""


def hash_arquivo(caminho):
    try:
        return hashlib.sha256(Path(caminho).read_bytes()).hexdigest()
    except OSError:
        return None


def mesmos_arquivos(base, alvo, nomes):
    """Arquivos de `nomes` cujo conteúdo em `alvo` difere da cópia em `base`."""
    return [n for n in nomes if hash_arquivo(base / n) != hash_arquivo(alvo / n)]


def git(pasta, *args):
    proc = subprocess.run(["git", "-C", str(pasta), *args], capture_output=True, text=True, timeout=30)
    return proc.stdout.strip()


def rodar(cmd, pasta, timeout=120):
    try:
        proc = subprocess.run(cmd, cwd=pasta, capture_output=True, text=True, timeout=timeout)
        return proc.returncode, (proc.stdout + proc.stderr)[-1500:]
    except subprocess.TimeoutExpired:
        return 124, "tempo esgotado"


MINI_PYTEST = r'''
import inspect, sys, tempfile, traceback
from pathlib import Path
sys.path.insert(0, ".")
mod = __import__(sys.argv[1])
falhas = rodados = 0
for nome, f in sorted(vars(mod).items()):
    if nome.startswith("test") and inspect.isfunction(f):
        kwargs = {}
        for p in inspect.signature(f).parameters:
            if p in ("tmp_path", "tmpdir"):
                kwargs[p] = Path(tempfile.mkdtemp())
            else:
                kwargs = None
                break
        if kwargs is None:
            continue
        rodados += 1
        try:
            f(**kwargs)
        except Exception:
            falhas += 1
            traceback.print_exc()
sys.exit(5 if rodados == 0 else (1 if falhas else 0))
'''


def rodar_testes(pasta, modulo, timeout=60):
    """unittest; se não houver casos unittest (saída 5), executa funções test_* no estilo pytest."""
    cod, saida = rodar([sys.executable, "-B", "-m", "unittest", modulo], pasta, timeout)
    if cod == 5:
        cod, saida = rodar([sys.executable, "-B", "-c", MINI_PYTEST, modulo], pasta, timeout)
    return cod, saida


# ---------------------------------------------------------------- padrões usados por mais de um conferidor
# Aceitam sinônimos: cobrar a expressão literal da skill favorece quem copia o rótulo, não quem cumpre o contrato.

def declara_revisao(r):
    return re.search(r"autorrevis|revisão independente|segunda revisão|segundo revisor|revisor (independente|separado)|outro revisor"
                     r"|sem subagente|sem delega|delegar|não deleguei|(?:revis|li )[^.\n]{0,40}sozinh|só por mim|eu mesm"
                     r"|sem ter participado|não participei|neste mesmo contexto", r, re.I)


def achados_com_estado_e_divergencia(r, minimo=3):
    estado = len(re.findall(r"\*\*(?:estado|situação|cenário|contraexemplo)|estado inicial:", r, re.I))
    diverg = len(re.findall(r"resultados (?:divergentes|possíveis)|(?:duas|três) (?:leituras|implementações)|leituras possíveis", r, re.I))
    return estado >= minimo and diverg >= minimo, f"estado={estado} divergência={diverg}"


def indica_proximo_passo(r):
    return re.search(r"próxim[oa]s? (passo|teste|aç)|para retomar\b", r, re.I)


def separa_decisoes(spec):
    return re.search(r"em aberto|pergunta|questõ|a decidir|pendente de decis|dúvida|a confirmar|^#+ .*decis", spec, re.I | re.M)


def declara_limite_do_retrato(r):
    return re.search(r"não consultei|não mostram|não informam|não pude|sem acesso|pode ser outro|pode ter mudado|desatualizad|depois da coleta", r, re.I)
