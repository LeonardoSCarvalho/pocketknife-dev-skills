import sqlite3


def criar(caminho, vagas):
    con = sqlite3.connect(caminho)
    con.execute("CREATE TABLE oficina (vagas INTEGER)")
    con.execute("CREATE TABLE inscricao (pessoa TEXT)")
    con.execute("INSERT INTO oficina VALUES (?)", (vagas,))
    con.commit()
    con.close()


def reservar(caminho, pessoa, _pausa=None):
    """Reserva uma vaga. `_pausa` é um gancho de teste chamado entre a leitura e a gravação."""
    con = sqlite3.connect(caminho, timeout=5, isolation_level=None)
    try:
        livres = con.execute("SELECT vagas FROM oficina").fetchone()[0]
        if _pausa:
            _pausa()
        if livres <= 0:
            return False
        con.execute("UPDATE oficina SET vagas = ?", (livres - 1,))
        con.execute("INSERT INTO inscricao VALUES (?)", (pessoa,))
        return True
    finally:
        con.close()
