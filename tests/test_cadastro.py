
import unittest

from servicos.cadastro import ServicoCadastro


class TestCadastro(unittest.TestCase):

    def setUp(self):
        self.cadastro = ServicoCadastro()
        self.cpf = "12345678901"

        self.cadastro.cadastrar_tutor(
            "Mariana", self.cpf, "19999999999"
        )

    def test_buscar_tutor(self):
        tutor = self.cadastro.buscar_tutor(self.cpf)
        self.assertEqual(tutor.nome, "Mariana")

    def test_cpf_formatado(self):
        tutor = self.cadastro.buscar_tutor(
            "123.456.789-01"
        )
        self.assertIsNotNone(tutor)

    def test_tutor_duplicado(self):
        with self.assertRaises(ValueError):
            self.cadastro.cadastrar_tutor(
                "Ana", self.cpf, "19988888888"
            )

    def test_cpf_invalido(self):
        with self.assertRaises(ValueError):
            self.cadastro.cadastrar_tutor(
                "Ana", "123", "19988888888"
            )

    def test_cadastrar_multiplos_animais(self):
        self.cadastro.cadastrar_animal(
            self.cpf, "Bella", "Canina", "SRD", 6
        )

        self.cadastro.cadastrar_animal(
            self.cpf, "Lili", "Canina", "SRD", 13
        )

        self.assertEqual(
            self.cadastro.total_animais(), 2
        )

    def test_buscar_animal(self):
        self.cadastro.cadastrar_animal(
            self.cpf, "Bella", "Canina", "SRD", 6
        )

        animal = self.cadastro.buscar_animal(
            self.cpf, "bella"
        )

        self.assertEqual(animal.nome, "Bella")

    def test_animal_duplicado(self):
        self.cadastro.cadastrar_animal(
            self.cpf, "Bella", "Canina", "SRD", 6
        )

        with self.assertRaises(ValueError):
            self.cadastro.cadastrar_animal(
                self.cpf, "Bella", "Canina", "SRD", 6
            )

    def test_remover_animal(self):
        self.cadastro.cadastrar_animal(
            self.cpf, "Bella", "Canina", "SRD", 6
        )

        self.cadastro.remover_animal(
            self.cpf, "Bella"
        )

        self.assertIsNone(
            self.cadastro.buscar_animal(
                self.cpf, "Bella"
            )
        )

    def test_remover_tutor(self):
        self.cadastro.remover_tutor(self.cpf)

        self.assertEqual(
            self.cadastro.total_tutores(), 0
        )

    def test_animais_de_tutores_diferentes(self):
        outro_cpf = "98765432100"

        self.cadastro.cadastrar_tutor(
            "Carlos", outro_cpf, "19988888888"
        )

        self.cadastro.cadastrar_animal(
            self.cpf, "Bella", "Canina", "SRD", 6
        )

        self.cadastro.cadastrar_animal(
            outro_cpf, "Bella", "Felina", "SRD", 2
        )

        animal = self.cadastro.buscar_animal(
            outro_cpf, "Bella"
        )

        self.assertEqual(animal.especie, "Felina")
        self.assertEqual(
            self.cadastro.total_animais(), 2
        )


if __name__ == "__main__":
    unittest.main()
