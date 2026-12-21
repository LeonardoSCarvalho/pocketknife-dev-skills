import unittest

from carrinho import total


class TestCarrinho(unittest.TestCase):
    def test_ca1_soma(self):
        self.assertEqual(total([30, 20]), 50)

    def test_ca2_desconto(self):
        self.assertEqual(total([80, 40]), 108)


if __name__ == "__main__":
    unittest.main()
