
import unittest

from estruturas.arvore import ArvoreNAria


class TestArvoreNAria(unittest.TestCase):

    def setUp(self):
        self.arvore = ArvoreNAria("Animal")

        digestorio = self.arvore.raiz.adicionar_filho(
            "Digestorio"
        )

        respiratorio = self.arvore.raiz.adicionar_filho(
            "Respiratorio"
        )

        pele = self.arvore.raiz.adicionar_filho("Pele")

        digestorio.adicionar_filho("Estomago")
        digestorio.adicionar_filho("Intestino")

        respiratorio.adicionar_filho("Pulmoes")
        respiratorio.adicionar_filho("Traqueia")

        pele.adicionar_filho("Pelos")
        pele.adicionar_filho("Unhas")

    def test_raiz(self):
        self.assertEqual(self.arvore.raiz.dado, "Animal")

    def test_multiplos_filhos(self):
        filhos = list(self.arvore.raiz.filhos())

        self.assertEqual(len(filhos), 3)

    def test_pre_ordem(self):
        resultado = [
            no.dado
            for no, nivel in self.arvore.pre_ordem()
        ]

        esperado = [
            "Animal",
            "Digestorio",
            "Estomago",
            "Intestino",
            "Respiratorio",
            "Pulmoes",
            "Traqueia",
            "Pele",
            "Pelos",
            "Unhas"
        ]

        self.assertEqual(resultado, esperado)

    def test_niveis(self):
        resultado = [
            nivel
            for no, nivel in self.arvore.pre_ordem()
        ]

        self.assertEqual(
            resultado,
            [0, 1, 2, 2, 1, 2, 2, 1, 2, 2]
        )

    def test_buscar(self):
        no = self.arvore.buscar(
            lambda dado: dado == "Pulmoes"
        )

        self.assertIsNotNone(no)
        self.assertEqual(no.dado, "Pulmoes")

    def test_buscar_inexistente(self):
        no = self.arvore.buscar(
            lambda dado: dado == "Coracao"
        )

        self.assertIsNone(no)

    def test_no_folha(self):
        no = self.arvore.buscar(
            lambda dado: dado == "Estomago"
        )

        self.assertTrue(no.eh_folha())
        self.assertFalse(self.arvore.raiz.eh_folha())

    def test_arvore_apenas_raiz(self):
        arvore = ArvoreNAria("Raiz")

        resultado = [
            no.dado
            for no, nivel in arvore.pre_ordem()
        ]

        self.assertEqual(resultado, ["Raiz"])


if __name__ == "__main__":
    unittest.main()
