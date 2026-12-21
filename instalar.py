"""Instala Pocketknife Dev Skills sem substituir instalações anteriores."""

import argparse
from pathlib import Path
import sys


SKILLS = (
    "pocketknife-preparar-projeto",
    "pocketknife-definir-padroes",
    "pocketknife-especificar",
    "pocketknife-revisar-spec",
    "pocketknife-design",
    "pocketknife-registrar-adr",
    "pocketknife-criar-tarefas",
    "pocketknife-implementar",
    "pocketknife-testar-limites",
    "pocketknife-verificar",
    "pocketknife-acompanhar-pr",
    "pocketknife-retomar",
    "pocketknife-aprender",
)
FERRAMENTAS = {"pocketknife-especificar", "pocketknife-criar-tarefas", "pocketknife-implementar",
               "pocketknife-verificar", "pocketknife-aprender"}
PACOTE = Path(__file__).resolve().parent / "skills"


# Diretórios pessoais e relativos à raiz do projeto, respectivamente.
AGENTES = {
    "codex": (".agents/skills", ".agents/skills"),
    "claude": (".claude/skills", ".claude/skills"),
    "antigravity": (".gemini/config/skills", ".agents/skills"),
}


class Argumentos(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, "Argumentos inválidos. Consulte python3 instalar.py --help\n")


def destinos(parser, args):
    if args.destino is not None:
        if str(args.destino).startswith("-"):
            parser.exit(2, "Opção inválida. Para um diretório iniciado por hífen, use caminho absoluto\n")
        if args.agente or args.projeto or args.pessoal:
            parser.exit(2, "Escolha destino explícito ou seleção por agente\n")
        return [args.destino.absolute()]
    if not args.agente:
        parser.exit(2, "Indique --agente ou um destino explícito\n")
    projeto = args.projeto is not None
    raiz = args.projeto.absolute() if projeto else Path.home().absolute()
    if projeto and not raiz.is_dir():
        parser.exit(2, "Indique uma pasta de projeto existente\n")
    agentes = AGENTES if "todos" in args.agente else args.agente
    return list(dict.fromkeys(raiz / AGENTES[a][int(projeto)] for a in agentes))


def conferir_caminho(caminho):
    for parte in [*reversed(caminho.parents), caminho]:
        if parte.is_symlink() or getattr(parte, "is_junction", lambda: False)():
            sys.exit("Link simbólico ou junção no caminho. Use um diretório físico")
        if parte.exists() and not parte.is_dir():
            sys.exit("O caminho contém um arquivo no lugar de uma pasta")


def instalar(pastas, nomes):
    if len(set(nomes)) != len(nomes):
        sys.exit("Seleção repetida")
    for indice, pasta in enumerate(pastas, 1):
        conferir_caminho(pasta)
        for nome in nomes:
            alvo = pasta / nome
            if alvo.is_symlink() or alvo.exists():
                sys.exit(f"Destino ocupado por {nome} na pasta {indice} de {len(pastas)}. Nada foi copiado")

    arquivos = {}
    for nome in nomes:
        itens = [(nome, "SKILL.md"), (nome, "agents/openai.yaml")]
        if nome in FERRAMENTAS:
            itens += [("pocketknife-verificar", "references/formato.md"),
                      ("pocketknife-verificar", "scripts/pocketknife.py")]
        for origem, relativo in itens:
            fonte = PACOTE / origem / relativo
            conferir_caminho(fonte.parent)
            if fonte.is_symlink() or not fonte.is_file():
                sys.exit("Recurso ausente ou link inesperado no pacote")
            arquivos[Path(nome) / relativo] = fonte.read_bytes()

    for pasta in pastas:
        pasta.mkdir(parents=True, exist_ok=True)
        for nome in nomes:
            (pasta / nome).mkdir()
        for relativo, dados in arquivos.items():
            alvo = pasta / relativo
            alvo.parent.mkdir(exist_ok=True)
            with alvo.open("xb") as arquivo:
                arquivo.write(dados)
    print(f"Pocketknife Dev Skills instalado em {len(pastas)} pasta(s), com {len(nomes)} skill(s) por pasta")


if __name__ == "__main__":
    parser = Argumentos(description=__doc__, allow_abbrev=False)
    parser.add_argument("destino", nargs="?", type=Path, help="Pasta explícita para as skills")
    parser.add_argument("--agente", choices=[*AGENTES, "todos"], action="append",
                        help="Cliente a configurar (repetível)")
    escopo = parser.add_mutually_exclusive_group()
    escopo.add_argument("--pessoal", action="store_true", help="Instalar para o usuário (padrão)")
    escopo.add_argument("--projeto", type=Path, metavar="PASTA", help="Raiz de um projeto existente")
    parser.add_argument("--skill", choices=SKILLS, action="append", help="Seleção repetível")
    args = parser.parse_args()
    try:
        instalar(destinos(parser, args), args.skill or SKILLS)
    except (OSError, RuntimeError) as erro:
        sys.exit(f"Falha de cópia ({type(erro).__name__}). Confira o destino antes de repetir")
