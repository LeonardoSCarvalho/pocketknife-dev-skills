import sqlite3
from contextlib import closing


def guardar(banco, texto):
    if not 1 <= len(texto) <= 3:
        raise ValueError("Use de um a três caracteres")
    with closing(sqlite3.connect(banco)) as conexao, conexao:
        conexao.execute("CREATE TABLE IF NOT EXISTS notas (texto TEXT NOT NULL)")
        conexao.execute("INSERT INTO notas VALUES (?)", (texto,))
