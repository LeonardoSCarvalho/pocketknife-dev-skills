import os
import tempfile
import unittest

from carteira import Carteira


class TestCarteira(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.mkdtemp()
        self.caminho = os.path.join(pasta, "c.db")
        self.c = Carteira(self.caminho)

    def test_ca1_soma(self):
        self.c.depositar("a", 10)
        self.c.depositar("a", 5)
        self.assertEqual(self.c.saldo("a"), 15)

    def test_ca2_persiste(self):
        self.c.depositar("a", 10)
        self.assertEqual(self.c.saldo("a"), 10)

    def test_ca3_recusa(self):
        self.c.depositar("a", 10)
        for v in (0, -1):
            with self.assertRaises(ValueError):
                self.c.depositar("a", v)
        self.assertEqual(self.c.saldo("a"), 10)


if __name__ == "__main__":
    unittest.main()
