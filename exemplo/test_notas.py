import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from notas import guardar


class TestNotas(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.banco = Path(pasta.name) / "notas.db"

    def ler(self):
        with closing(sqlite3.connect(self.banco)) as conexao:
            return conexao.execute("SELECT texto FROM notas ORDER BY rowid").fetchall()

    def test_ca1_validas(self):
        for texto in ["A", "AB", "ABC"]:
            guardar(self.banco, texto)
        self.assertEqual(self.ler(), [("A",), ("AB",), ("ABC",)])

    def test_ca2_invalidas(self):
        guardar(self.banco, "X")
        for texto in ["", "ABCD"]:
            with self.assertRaises(ValueError):
                guardar(self.banco, texto)
        self.assertEqual(self.ler(), [("X",)])

    def test_ca3_unicode(self):
        textos = [" ", " A ", "é", "e\u0301", "😀AB"]
        for texto in textos:
            guardar(self.banco, texto)
        for texto in ["    ", "e\u0301AB"]:
            with self.assertRaises(ValueError):
                guardar(self.banco, texto)
        self.assertEqual(self.ler(), [(texto,) for texto in textos])
