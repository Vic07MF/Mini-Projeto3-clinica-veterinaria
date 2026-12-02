
import unittest

from estruturas.fila import Fila


class TestFila(unittest.TestCase):

    def setUp(self):
        self.fila = Fila()

    def test_fila_vazia(self):
        self.assertTrue(self.fila.esta_vazia())
        self.assertEqual(len(self.fila), 0)

    def test_enfileirar(self):
        self.fila.enfileirar("Bella")
        self.fila.enfileirar("Luna")

        self.assertEqual(len(self.fila), 2)
        self.assertEqual(list(self.fila), ["Bella", "Luna"])

    def test_ordem_fifo(self):
        self.fila.enfileirar("Bella")
        self.fila.enfileirar("Luna")
        self.fila.enfileirar("Thor")

        self.assertEqual(self.fila.desenfileirar(), "Bella")
        self.assertEqual(self.fila.desenfileirar(), "Luna")
        self.assertEqual(self.fila.desenfileirar(), "Thor")

    def test_consultar(self):
        self.fila.enfileirar("Bella")

        self.assertEqual(self.fila.consultar(), "Bella")
        self.assertEqual(len(self.fila), 1)

    def test_desenfileirar_vazia(self):
        self.assertIsNone(self.fila.desenfileirar())

    def test_consultar_vazia(self):
        self.assertIsNone(self.fila.consultar())

    def test_reutilizar_fila(self):
        self.fila.enfileirar("Bella")
        self.fila.desenfileirar()

        self.assertTrue(self.fila.esta_vazia())

        self.fila.enfileirar("Luna")

        self.assertEqual(self.fila.consultar(), "Luna")
        self.assertEqual(len(self.fila), 1)


if __name__ == "__main__":
    unittest.main()
