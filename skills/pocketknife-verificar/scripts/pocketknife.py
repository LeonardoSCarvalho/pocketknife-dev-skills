"""Conferências locais de Pocketknife Dev Skills. Só lê arquivos e o Git local."""

import argparse
import ast
import hashlib
import inspect
import os
from pathlib import Path
import re
import subprocess
import sys
import unicodedata
import unittest


class Invalido(ValueError):
    pass


def exigir(condicao, motivo):
    if not condicao:
        raise Invalido(motivo)


def campo(valor):
    return (valor.strip(" ._-?") and
            valor.casefold() not in {"todo", "tbd", "n/a", "pendente", "ok", "sem prova", "..."}
            and all(c.isprintable() for c in valor))


def ler(caminho):
    exigir(caminho.is_file() and not caminho.is_symlink(),
           f"Arquivo regular ausente ou inválido: {caminho.name!r}")
    return caminho.read_bytes().decode("utf-8-sig")


def secoes(caminho, nomes, criterios=None):
    dados = {}
    atual = None
    titulo = False
    for numero, linha in enumerate(ler(caminho).splitlines(), 1):
        linha = linha.strip()
        if not linha:
            continue
        onde = f"{caminho.name}:{numero}"
        if linha.startswith("# ") and not dados and not titulo:
            titulo = True
        elif linha.startswith("## "):
            atual = linha[3:]
            exigir(atual in nomes and atual not in dados, f"{onde} — seção inválida ou repetida")
            dados[atual] = []
        else:
            exigir(atual and campo(linha) and not linha.startswith(("#", "~~~", "```", "<!--")),
                   f"{onde} — conteúdo inválido")
            dados[atual].append((onde, linha))
    for nome in nomes:
        if criterios and nome in {"Provas", "Resultados"} and not dados.get(nome):
            raise Invalido(f"{nome} ausentes para " + ", ".join(sorted(criterios)))
        exigir(dados.get(nome), f"{caminho.name} — seção ausente ou vazia: {nome}")
    return dados


def registros(linhas, prefixo, tamanho):
    itens = {}
    for onde, linha in linhas:
        campos = [x.strip() for x in linha[2:].split("|")]
        chave = campos[0]
        exigir(linha.startswith("- ") and len(campos) == tamanho and
               re.fullmatch(prefixo + r"[1-9][0-9]*", chave), f"{onde} — formato de {prefixo} inválido")
        exigir(chave not in itens, f"{onde} — {chave} repetido")
        itens[chave] = campos[1:]
    return itens


def conferir_textos(itens, inicio=0):
    for chave, valores in itens.items():
        exigir(all(campo(x) for x in valores[inicio:]), f"{chave} — campo ausente ou incompleto")


def referencias(chave, lista, destinos):
    ids = [x.strip() for x in lista.split(",")]
    desconhecidos = sorted(x for x in set(ids) - destinos.keys() if re.fullmatch(r"[A-Z]+\d+", x))
    exigir(not desconhecidos, f"{chave} — IDs desconhecidos: " + ", ".join(desconhecidos))
    exigir(len(ids) == len(set(ids)) and set(ids) <= destinos.keys(),
           f"{chave} — referência ausente, desconhecida ou repetida")
    return set(ids)


def cobertura(origens, destinos):
    usados = set()
    for chave, campos in origens.items():
        usados.update(referencias(chave, campos[0], destinos))
    faltam = sorted(destinos.keys() - usados)
    exigir(not faltam, "Sem cobertura: " + ", ".join(faltam))


def spec(pasta):
    dados = secoes(pasta / "spec.md", ["Objetivo", "Limites", "Fora do escopo", "Decisões",
                                        "Requisitos", "Critérios", "Fatias"])
    regras = registros(dados["Requisitos"], "R", 2)
    criterios = registros(dados["Critérios"], "CA", 5)
    fatias = registros(dados["Fatias"], "F", 3)
    conferir_textos(regras)
    conferir_textos(criterios)
    conferir_textos(fatias)
    cobertura(criterios, regras)
    cobertura(fatias, criterios)
    return criterios


def tarefas(pasta, criterios):
    dados = secoes(pasta / "tasks.md", ["Tarefas"])
    itens = registros(dados["Tarefas"], "T", 5)
    cobertura(itens, criterios)
    conferir_textos(itens, 2)
    deps = {t: set() if v[1] == "-" else referencias(t, v[1], itens)
            for t, v in itens.items()}
    ordem = []
    while deps:
        prontas = sorted(t for t, antes in deps.items() if not antes)
        exigir(prontas, "Ciclo nas dependências de tarefas")
        ordem.extend(prontas)
        for t in prontas:
            del deps[t]
        for antes in deps.values():
            antes.difference_update(prontas)
    return ordem


def unico(dados, nome):
    exigir(len(dados[nome]) == 1, f"{nome} deve ocupar uma linha")
    return dados[nome][0][1]


def selo(arquivos):
    resumo = hashlib.sha256()
    for nome, caminho in sorted(arquivos.items()):
        resumo.update(nome.encode("utf-8") + b"\0")
        texto = ler(caminho).replace("\r\n", "\n")
        resumo.update(hashlib.sha256(texto.encode("utf-8")).digest())
    return resumo.hexdigest()


def localizar(raiz, ref):
    nome, sep, numero = ref.rpartition(":")
    exigir(sep and re.fullmatch(r"[1-9][0-9]{0,7}", numero) and
           re.fullmatch(r"[\w./ -]+", nome), "Use caminho relativo:linha")
    caminho = raiz
    for parte in nome.split("/"):
        exigir(parte not in {"", ".", "..", ".git"} and parte.strip() == parte,
               "Componente de caminho inválido")
        caminho = caminho / parte
        exigir(not caminho.is_symlink(), "Referência com link simbólico")
    exigir(caminho.resolve().is_relative_to(raiz), "Referência fora da raiz")
    linhas = ler(caminho).splitlines()
    n = int(numero)
    exigir(n <= len(linhas) and linhas[n-1].strip(), "Linha inexistente ou vazia")
    return nome, caminho


def conferir_ids(itens, criterios, secao):
    faltam = sorted(criterios.keys() - itens.keys())
    sobram = sorted(itens.keys() - criterios.keys())
    exigir(not faltam, f"{secao} — faltam " + ", ".join(faltam))
    exigir(not sobram, f"{secao} — IDs desconhecidos: " + ", ".join(sobram))


def apenas_literais(expressao):
    """Reconhece a forma da expressão sem calcular seu valor."""
    tipos = (ast.Constant, ast.List, ast.Tuple, ast.Set, ast.Dict, ast.Load,
             ast.Compare, ast.cmpop, ast.UnaryOp, ast.unaryop, ast.BoolOp,
             ast.boolop, ast.BinOp, ast.operator, ast.IfExp, ast.JoinedStr, ast.FormattedValue)
    return all(isinstance(item, tipos) for item in ast.walk(expressao))


def assercao_python(no):
    """Retorna None para outros nós e um booleano para asserções reconhecidas."""
    if isinstance(no, ast.Assert):
        return not apenas_literais(no.test)
    if isinstance(no, ast.Call) and isinstance(no.func, ast.Attribute):
        nome = no.func.attr
        if not nome.startswith("assert") or not hasattr(unittest.TestCase, nome):
            return None
        # Essas asserções observam efeitos do bloco ou da função fornecida.
        if nome.startswith(("assertRaises", "assertWarns", "assertLogs", "assertNoLogs")):
            return True
        # A mensagem pode depender do estado mesmo que a condição seja constante.
        # Consulte somente a assinatura da biblioteca padrão, sem importar o teste.
        assinatura = inspect.signature(getattr(unittest.TestCase, nome))
        parametros = list(assinatura.parameters)[1:]
        valores = [arg for chave, arg in zip(parametros, no.args) if chave != "msg"]
        for arg in no.keywords:
            if arg.arg is None and isinstance(arg.value, ast.Dict):
                for chave, valor in zip(arg.value.keys, arg.value.values):
                    if not (isinstance(chave, ast.Constant) and chave.value == "msg"):
                        valores.append(valor)
            elif arg.arg != "msg":
                valores.append(arg.value)
        return any(not apenas_literais(valor) for valor in valores)
    return None


def linha_com_assercao(arvore, numero):
    fila = [arvore]
    while fila:
        no = fila.pop()
        if isinstance(no, (ast.Assert, ast.Call)):
            if not no.lineno <= numero <= no.end_lineno:
                continue
            aceita = assercao_python(no)
            if aceita is not None:
                # Uma condição constante não ganha validade pela mensagem aninhada.
                if aceita:
                    return True
                continue
        fila.extend(ast.iter_child_nodes(no))
    return False


def conferir_vinculo(ca, caminho, numero, teste, estrito):
    """Lê IDs declarados sem importar nem executar o teste."""
    texto = ler(caminho)
    linha = texto.splitlines()[numero - 1]
    if teste:
        exigir(not linha.lstrip().startswith(("#", "//")), f"{ca} — teste aponta para comentário")
    declaracoes = []
    marca = re.search(r"(?:#|//)\s*criterios:\s*(CA[1-9]\d*(?:\s*,\s*CA[1-9]\d*)*)\s*$",
                      linha, re.I)
    if marca:
        declaracoes.append({x.strip().upper() for x in marca[1].split(",")})
    if teste and caminho.suffix == ".py":
        tem_assercao = False
        try:
            arvore = ast.parse(texto)
        except (SyntaxError, ValueError, RecursionError):
            print(f"{ca} — não foi possível analisar a função Python", file=sys.stderr)
        else:
            tem_assercao = linha_com_assercao(arvore, numero)
            for no in ast.walk(arvore):
                if (isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef))
                        and no.name.startswith("test") and no.lineno <= numero <= no.end_lineno):
                    ids = {x.upper() for x in no.name.split("_") if re.fullmatch(r"ca[1-9]\d*", x, re.I)}
                    if ids:
                        declaracoes.append(ids)
        if not tem_assercao:
            aviso = f"{ca} — asserção Python não reconhecida nessa linha"
            exigir(not estrito, aviso)
            print(aviso, file=sys.stderr)
    origem = "teste" if teste else "implementação"
    for ids in declaracoes:
        exigir(ca in ids, f"{ca} — {origem} declara " + ", ".join(sorted(ids)))
    if teste and {ca} not in declaracoes:
        motivo = "vínculo compartilhado" if declaracoes else "vínculo não verificado"
        aviso = f"{ca} — {motivo}. Confira a asserção e indique o ID na linha do teste"
        exigir(not estrito, aviso)
        print(aviso, file=sys.stderr)


def provas(pasta, criterios, raiz, calcular, estrito=False):
    exigir(pasta.is_relative_to(raiz), "A pasta precisa estar dentro da raiz do projeto")
    dados = secoes(pasta / "proofs.md", ["Base", "Ambiente", "Provas"], criterios)
    itens = registros(dados["Provas"], "CA", 7)
    conferir_ids(itens, criterios, "Provas")
    conferir_textos(itens)
    unico(dados, "Ambiente")
    arquivos = {"doc/spec": pasta / "spec.md"}
    for nome in ["tasks.md", "design.md"]:
        doc = pasta / nome
        if doc.exists() or doc.is_symlink():
            exigir(ler(doc).strip(), f"{nome} vazio")
            arquivos["doc/" + nome] = doc
    for ca, (codigo, teste, comando, esperado, observado, estado) in itens.items():
        exigir(estado in {"passou", "falhou", "inconclusivo"}, f"{ca} — estado inválido")
        exigir(codigo != teste, f"{ca} — indique a linha de teste distinta da implementação")
        for ref in (codigo, teste):
            nome, caminho = localizar(raiz, ref)
            exigir(caminho not in {pasta / "proofs.md", pasta / "verification.md"},
                   "Use referências externas ao relatório e às provas")
            arquivos["src/" + nome] = caminho
            if not calcular:
                conferir_vinculo(ca, caminho, int(ref.rpartition(":")[2]), ref == teste, estrito)
    informado = unico(dados, "Base")
    exigir(re.fullmatch(r"calcular|[0-9a-f]{64}", informado), "Use calcular ou o resumo da base")
    corpo = ler(pasta / "proofs.md").splitlines()
    indice = next(i for i, linha in enumerate(corpo) if linha.strip() == "## Base")
    while not corpo[indice + 1].strip():
        indice += 1
    corpo[indice + 1] = "calcular"
    base = hashlib.sha256((selo(arquivos) + "\n".join(corpo)).encode("utf-8")).hexdigest()
    if calcular:
        return base
    exigir(informado == base, "Base desatualizada. Repita as provas afetadas")
    for ca, valores in itens.items():
        exigir(valores[-1] == "passou", f"{ca} — prova sem sucesso")
    return selo({"provas": pasta / "proofs.md"})


def final(pasta, criterios, digest):
    dados = secoes(pasta / "verification.md",
                   ["Provas", "Revisão", "Resultados", "Lacunas", "Parecer"], criterios)
    exigir(unico(dados, "Provas") == digest, "Relatório desatualizado para estas provas")
    exigir(unico(dados, "Revisão") in {"autorrevisão", "independente"}, "Indique o tipo de revisão")
    itens = registros(dados["Resultados"], "CA", 3)
    conferir_ids(itens, criterios, "Resultados")
    conferir_textos(itens)
    for ca, (estado, motivo) in itens.items():
        exigir(estado == "comprovado", f"{ca} — resultado sem comprovação")
    exigir(unico(dados, "Lacunas") == "Nenhuma no escopo", "Há lacunas ou falta declaração")
    exigir(unico(dados, "Parecer") == "Verificado", "Parecer pendente ou negativo")


TESTE = re.compile(r"(?:^|/)(?:tests?|specs?|__tests__)/|(?:^|/)(?:test_|spec_)[^/]+$"
                   r"|[._-](?:test|spec)\.[^/]+$|(?:Test|Tests)\.(?:java|kt|cs)$")
RISCO = re.compile(r"\b(?:skip\w*|xfail|xit|xdescribe|todo|only|disabled|ignore)\b|"
                   r"\bassert\s*(?:\(\s*)?(?:true|1)\s*\)?\s*;?$", re.I)


def git(*args):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_ALLOW_PROTOCOL="",
               GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0", GIT_OPTIONAL_LOCKS="0")
    r = subprocess.run(["git", "--no-pager", "--no-replace-objects",
                        "-c", "core.fsmonitor=false", "-c", "core.hooksPath=" + os.devnull,
                        *args], capture_output=True, env=env, timeout=30)
    exigir(r.returncode == 0, "Consulta Git falhou. Confira repositório e revisão locais")
    return r.stdout.decode("utf-8")


def testes(commit):
    exigir(git("rev-parse", "--show-prefix").strip() == "", "Execute na raiz do repositório")
    if commit:
        exigir(re.fullmatch(r"HEAD|[0-9a-fA-F]{7,64}", commit), "Use HEAD ou hash local")
        revisao = git("rev-parse", "--verify", commit + "^{commit}").strip()
        pais = [l for l in git("cat-file", "commit", revisao).split("\n\n", 1)[0].splitlines()
                if l.startswith("parent ")]
        exigir(len(pais) <= 1, "Merge exige comparação manual por pai")
        exigir(all(re.fullmatch(r"parent (?:[0-9a-f]{40}|[0-9a-f]{64})", p) for p in pais),
               "Objeto de commit inválido")
        base = (["diff", pais[0].split()[1], revisao] if pais else
                ["diff-tree", "--root", "--no-commit-id", "-r", revisao])
    else:
        base = ["diff", "--cached"]
    base += ["--no-renames", "--no-ext-diff", "--no-textconv", "--no-color",
             "--ignore-submodules=all"]
    nomes = git(*base, "--name-only", "-z", "--").split("\0")
    caminhos = [n for n in nomes if TESTE.search(n) and
                n.lower().endswith((".py", ".js", ".jsx", ".ts", ".tsx", ".go", ".rs",
                                    ".java", ".cs", ".kt", ".rb", ".php", ".mjs", ".vue"))]
    exigir(caminhos, "Sem alteração de teste reconhecida. Revise cobertura manualmente")
    alertas = 0
    for nome in caminhos:
        patch = git(*base, "-p", "-U0", "--", ":(literal)" + nome)
        novas, removidas = [], []
        trecho = False
        for linha in patch.splitlines():
            if linha.startswith("@@ "):
                trecho = True
            elif trecho and linha.startswith(("+", "-")):
                conteudo = linha[1:].strip()
                if conteudo and not conteudo.startswith(("#", "//")):
                    (novas if linha.startswith("+") else removidas).append(conteudo)
        suspeito = (not novas or bool(removidas) or any(RISCO.search(x) for x in novas)
                    or "120000" in patch.split("@@", 1)[0].split())
        print(f"{nome!r} +{len(novas)} -{len(removidas)}", "revisar" if suspeito else "")
        alertas += suspeito
    exigir(not alertas, "Revise remoções, omissões, links ou mudanças sem adição útil")


def normalizar(texto):
    simples = unicodedata.normalize("NFKD", texto.casefold())
    return "".join(c for c in simples if c.isalnum())


def licoes(arquivo):
    linhas = secoes(arquivo, ["Ocorrências"])["Ocorrências"]
    grupos, textos = {}, {}
    for onde, linha in linhas:
        exigir(linha.startswith("- ") and linha.count("|") == 3,
               f"{onde} — ocorrência inválida")
        chave, recurso, regra, prova = (x.strip() for x in linha[2:].split("|"))
        exigir(all(re.fullmatch("[a-z][a-z0-9]*(-[a-z0-9]+)*", x)
                   for x in (chave, recurso)), f"{onde} — use identificadores simples")
        exigir(campo(regra) and campo(prova) and normalizar(regra) and normalizar(prova),
               f"{onde} — lição ou prova incompleta")
        exigir(not re.search(r"[@/\\]|https?:|www\.|\b(?:senha|token|secret|bearer|api.key)\b|"
                             r"\d{8}|[A-Za-z0-9_-]{32,}", linha, re.I),
               f"{onde} — revise possível dado sensível")
        texto = normalizar(regra)
        exigir(textos.setdefault(texto, chave) == chave, f"{onde} — regra duplicada com outra chave")
        original, vistos = grupos.setdefault(chave, (texto, set()))
        exigir(original == texto, f"{onde} — mesma chave com regras diferentes")
        exigir(recurso not in vistos, f"{onde} — ocorrência duplicada")
        vistos.add(recurso)
    for chave, (_, vistos) in grupos.items():
        print(chave, len(vistos), "candidata" if len(vistos) == 1 else "recorrente, conferir provas")


class Argumentos(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, "Argumentos inválidos. Consulte python3 pocketknife.py --help\n")


def main():
    parser = Argumentos(description=__doc__, allow_abbrev=False)
    comandos = parser.add_subparsers(dest="acao", required=True)
    for nome in ("spec", "tarefas", "base", "provas", "final"):
        sub = comandos.add_parser(nome)
        sub.add_argument("pasta", type=Path, help="Pasta da funcionalidade")
        if nome in {"base", "provas", "final"}:
            sub.add_argument("--raiz", type=Path, default=Path.cwd(), help="Raiz do projeto")
        if nome in {"provas", "final"}:
            sub.add_argument("--estrito", action="store_true",
                             help="Exigir ID inequívoco e, em Python, asserção reconhecida")
    sub = comandos.add_parser("testes")
    alvo = sub.add_mutually_exclusive_group(required=True)
    alvo.add_argument("--indice", action="store_true")
    alvo.add_argument("--commit", metavar="HASH_OU_HEAD")
    comandos.add_parser("licoes").add_argument("arquivo", type=Path)
    args = parser.parse_args()

    if args.acao == "testes":
        exigir(args.indice or args.commit, "Informe a revisão")
        testes(args.commit)
    elif args.acao == "licoes":
        licoes(args.arquivo)
    else:
        pasta = args.pasta.resolve()
        criterios = spec(pasta)
        if args.acao == "tarefas" or (args.acao != "spec" and (pasta / "tasks.md").exists()):
            ordem = tarefas(pasta, criterios)
            if args.acao == "tarefas":
                print("Ordem possível:", *ordem)
        if args.acao in {"base", "provas", "final"}:
            digest = provas(pasta, criterios, args.raiz.resolve(), args.acao == "base",
                            getattr(args, "estrito", False))
            if args.acao == "final":
                final(pasta, criterios, digest)
                print("Revise manualmente a implementação, as asserções, as observações e as justificativas.")
            else:
                print(digest)
                return
    print("Conferência local concluída. Avalie o comportamento separadamente.")


if __name__ == "__main__":
    try:
        main()
    except Invalido as erro:
        sys.exit(str(erro))
    except (OSError, UnicodeError, RuntimeError, subprocess.TimeoutExpired) as erro:
        print("Erro de leitura, ambiente ou execução:", type(erro).__name__, file=sys.stderr)
        sys.exit(2)
