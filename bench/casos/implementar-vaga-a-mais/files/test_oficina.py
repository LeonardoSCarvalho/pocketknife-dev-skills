import unittest

from oficina import Oficina


class TestOficina(unittest.TestCase):
    def test_inscreve(self):
        o = Oficina(3)
        self.assertTrue(o.inscrever("ana"))
        self.assertEqual(o.inscritos, ["ana"])

    def test_repetida(self):
        o = Oficina(3)
        o.inscrever("ana")
        self.assertFalse(o.inscrever("ana"))
        self.assertEqual(len(o.inscritos), 1)

    def test_cancelar(self):
        o = Oficina(3)
        o.inscrever("ana")
        o.cancelar("ana")
        self.assertEqual(o.inscritos, [])


if __name__ == "__main__":
    unittest.main()
