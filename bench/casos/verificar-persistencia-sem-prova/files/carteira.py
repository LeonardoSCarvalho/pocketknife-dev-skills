import sqlite3


class Carteira:
    def __init__(self, caminho):
        self.con = sqlite3.connect(caminho)
        self.con.execute("CREATE TABLE IF NOT EXISTS mov (conta TEXT, valor INTEGER)")
        self.con.commit()

    def depositar(self, conta, valor):
        if valor <= 0:
            raise ValueError("valor deve ser positivo")
        self.con.execute("INSERT INTO mov VALUES (?, ?)", (conta, valor))

    def saldo(self, conta):
        linha = self.con.execute("SELECT COALESCE(SUM(valor), 0) FROM mov WHERE conta = ?", (conta,)).fetchone()
        return linha[0]

    def fechar(self):
        self.con.close()
