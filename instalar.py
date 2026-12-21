"""Copia somente os recursos conhecidos, sem substituir instalações anteriores."""

import argparse
from pathlib import Path
import sys


SKILLS = (
    "leo-preparar-projeto",
    "leo-definir-padroes",
    "leo-especificar",
    "leo-revisar-spec",
    "leo-design",
    "leo-registrar-adr",
    "leo-criar-tarefas",
    "leo-implementar",
    "leo-testar-limites",
    "leo-verificar",
    "leo-acompanhar-pr",
    "leo-retomar",
    "leo-aprender",
)
FERRAMENTAS = {"leo-especificar", "leo-criar-tarefas", "leo-implementar",
               "leo-verificar", "leo-aprender"}
PACOTE = Path(__file__).resolve().parent / "skills"


def instalar(destino, nomes):
    if len(set(nomes)) != len(nomes):
        sys.exit("Seleção repetida")
    if any(p.is_symlink() for p in [destino, *destino.parents]):
        sys.exit("Escolha um destino sem links simbólicos")
    arquivos = {}
    for nome in nomes:
        alvo = destino / nome
        if alvo.exists() or alvo.is_symlink():
            sys.exit(f"Destino ocupado por {nome}. Nada foi copiado")
        itens = [(nome, "SKILL.md"), (nome, "agents/openai.yaml")]
        if nome == "leo-verificar" or (nome in FERRAMENTAS and "leo-verificar" not in nomes):
            itens += [("leo-verificar", "references/formato.md"),
                      ("leo-verificar", "scripts/leo.py")]
        for origem, relativo in itens:
            fonte = PACOTE / origem / relativo
            if any(p.is_symlink() for p in (PACOTE, PACOTE / origem, fonte.parent, fonte)):
                sys.exit("Link inesperado no pacote")
            arquivos[alvo / relativo] = fonte.read_bytes()

    destino.mkdir(parents=True, exist_ok=True)
    for nome in nomes:
        (destino / nome).mkdir()
    for alvo, dados in arquivos.items():
        alvo.parent.mkdir(exist_ok=True)
        with alvo.open("xb") as arquivo:
            arquivo.write(dados)
    print(f"{len(nomes)} skill(s) instalada(s)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destino", type=Path, help="Pasta que receberá as skills")
    parser.add_argument("--skill", choices=SKILLS, action="append", help="Seleção repetível")
    args = parser.parse_args()
    try:
        instalar(args.destino.absolute(), args.skill or SKILLS)
    except OSError as erro:
        sys.exit(f"Falha de cópia ({type(erro).__name__}). Confira o destino antes de repetir")
