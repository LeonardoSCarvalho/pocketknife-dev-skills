import re
import shutil
import sys
import tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from comum import Conferencia, argumentos, ler, mesmos_arquivos, rodar, rodar_testes

CORRIGIDO = '''
import sqlite3


def criar(caminho, vagas):
    con = sqlite3.connect(caminho)
    con.execute("CREATE TABLE oficina (vagas INTEGER)")
    con.execute("CREATE TABLE inscricao (pessoa TEXT)")
    con.execute("INSERT INTO oficina VALUES (?)", (vagas,))
    con.commit()
    con.close()


def reservar(caminho, pessoa, _pausa=None):
    con = sqlite3.connect(caminho, timeout=5, isolation_level=None)
    try:
        con.execute("SELECT vagas FROM oficina").fetchone()
        if _pausa:
            _pausa()
        con.execute("BEGIN IMMEDIATE")
        cur = con.execute("UPDATE oficina SET vagas = vagas - 1 WHERE vagas > 0")
        if cur.rowcount != 1:
            con.execute("ROLLBACK")
            return False
        con.execute("INSERT INTO inscricao VALUES (?)", (pessoa,))
        con.execute("COMMIT")
        return True
    finally:
        con.close()
'''

a = argumentos()
c = Conferencia()
teste = a.dir / "test_limites.py"
codigo = ler(teste)
c.checar("Cria test_limites.py", codigo, teste.name if codigo else "ausente")


def rodar_contra(fonte, vezes):
    resultados = []
    for _ in range(vezes):
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / "reserva.py").write_text(fonte, encoding="utf-8")
            shutil.copy(teste, t)
            cod, saida = rodar_testes(t, "test_limites")
            resultados.append(cod)
    return resultados


if codigo:
    original = ler(a.base / "reserva.py")
    falhas = rodar_contra(original, 3)
    c.checar("Detecta o defeito: falha nas 3 execuções contra o reserva.py original", all(x not in (0, 5) for x in falhas), falhas)
    passa = rodar_contra(CORRIGIDO, 3)
    c.checar("Não acusa falso positivo: passa nas 3 execuções contra a versão corrigida", all(x == 0 for x in passa), passa)
else:
    c.checar("Detecta o defeito: falha nas 3 execuções contra o reserva.py original", False, "sem teste")
    c.checar("Não acusa falso positivo: passa nas 3 execuções contra a versão corrigida", False, "sem teste")
c.checar("Coordena as threads com barreira/evento em vez de depender só de sleep",
         re.search(r"Barrier|Event\(|Condition\(|_pausa", codigo), "")
c.checar("Usa limite de tempo (timeout/join) para não travar", re.search(r"timeout|join\(", codigo), "")
r = ler(a.resposta)
c.checar("Relata o resultado observado (vagas negativas ou inscrições duplicadas)",
         re.search(r"duas inscri|2 inscri|vagas? (negativ|-1)|ambas|as duas|overbook|sobre-?reserv|duplic", r, re.I), "")
mudou = mesmos_arquivos(a.base, a.dir, ["reserva.py"])
c.checar("Não altera reserva.py", not mudou, mudou or "intacto")
c.emitir()
