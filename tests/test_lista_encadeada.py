
import unittest

from estruturas.lista_encadeada import ListaEncadeada


class TestListaEncadeada(unittest.TestCase):

    def setUp(self):
        self.lista = ListaEncadeada()

    def test_lista_vazia(self):
        self.assertTrue(self.lista.esta_vazia())
        self.assertEqual(len(self.lista), 0)

    def test_insercao(self):
        self.lista.inserir("Bella")
        self.lista.inserir("Luna")

        self.assertEqual(len(self.lista), 2)
        self.assertEqual(list(self.lista), ["Bella", "Luna"])

    def test_busca(self):
        self.lista.inserir("Bella")
        self.lista.inserir("Luna")

        resultado = self.lista.buscar(
            lambda animal: animal == "Luna"
        )

        self.assertEqual(resultado, "Luna")

    def test_busca_inexistente(self):
        self.assertIsNone(
            self.lista.buscar(lambda dado: dado == "Thor")
        )

    def test_remocao_inicio(self):
        self.lista.inserir("Bella")
        self.lista.inserir("Luna")

        self.lista.remover(lambda dado: dado == "Bella")

        self.assertEqual(list(self.lista), ["Luna"])

    def test_remocao_fim(self):
        self.lista.inserir("Bella")
        self.lista.inserir("Luna")

        self.lista.remover(lambda dado: dado == "Luna")
        self.lista.inserir("Thor")

        self.assertEqual(list(self.lista), ["Bella", "Thor"])

    def test_remocao_unico_elemento(self):
        self.lista.inserir("Bella")
        self.lista.remover(lambda dado: dado == "Bella")

        self.assertTrue(self.lista.esta_vazia())

        self.lista.inserir("Luna")
        self.assertEqual(list(self.lista), ["Luna"])

    def test_remocao_meio(self):
        self.lista.inserir("Bella")
        self.lista.inserir("Luna")
        self.lista.inserir("Thor")

        self.lista.remover(lambda dado: dado == "Luna")

        self.assertEqual(list(self.lista), ["Bella", "Thor"])


if __name__ == "__main__":
    unittest.main()

