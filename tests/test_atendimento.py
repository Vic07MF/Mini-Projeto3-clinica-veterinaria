
import unittest

from servicos.cadastro import ServicoCadastro
from servicos.atendimento import ServicoAtendimento


class TestAtendimento(unittest.TestCase):

    def setUp(self):
        self.cadastro = ServicoCadastro()
        self.cpf = "12345678901"

        self.cadastro.cadastrar_tutor(
            "Victoria", self.cpf, "99999999999"
        )

        for nome in ("Bella", "Lili", "Agnes", "Nico"):
            self.cadastro.cadastrar_animal(
                self.cpf, nome, "Canina", "SRD", 5
            )

        self.servico = ServicoAtendimento(
            self.cadastro,
            quantidade_consultorios=1
        )

    def registrar(self, nome, emergencia=False):
        return self.servico.registrar_chegada(
            self.cpf,
            nome,
            "Queixa de teste",
            emergencia
        )

    def test_fila_normal(self):
        self.registrar("Bella")
        self.registrar("Lili")

        self.assertEqual(
            self.servico.proximo_animal().animal.nome,
            "Bella"
        )

    def test_prioridade_emergencia(self):
        self.registrar("Bella")
        self.registrar("Agnes", True)

        self.assertEqual(
            self.servico.proximo_animal().animal.nome,
            "Agnes"
        )

    def test_fifo_entre_emergencias(self):
        self.registrar("Bella")
        self.registrar("Agnes", True)
        self.registrar("Nico", True)

        primeiro = self.servico.chamar_proximo()

        self.assertEqual(
            primeiro.atendimento.animal.nome,
            "Agnes"
        )

        self.servico.liberar_consultorio(1)

        segundo = self.servico.chamar_proximo()

        self.assertEqual(
            segundo.atendimento.animal.nome,
            "Nico"
        )

    def test_fifo_entre_normais(self):
        self.registrar("Bella")
        self.registrar("Lili")

        primeiro = self.servico.chamar_proximo()

        self.assertEqual(
            primeiro.atendimento.animal.nome,
            "Bella"
        )

        self.servico.liberar_consultorio(1)

        segundo = self.servico.chamar_proximo()

        self.assertEqual(
            segundo.atendimento.animal.nome,
            "Lili"
        )

    def test_consultorio_ocupado(self):
        self.registrar("Bella")
        self.registrar("Lili")

        self.servico.chamar_proximo()

        with self.assertRaises(ValueError):
            self.servico.chamar_proximo()

        self.assertEqual(
            self.servico.total_espera(), 1
        )

    def test_liberar_consultorio(self):
        self.registrar("Bella")
        self.servico.chamar_proximo()

        self.servico.liberar_consultorio(1)

        self.assertEqual(
            self.servico.total_consultorios_livres(),
            1
        )

    def test_atendimento_duplicado(self):
        self.registrar("Bella")

        with self.assertRaises(ValueError):
            self.registrar("Bella")

    def test_fila_vazia(self):
        self.assertIsNone(
            self.servico.proximo_animal()
        )

        with self.assertRaises(ValueError):
            self.servico.chamar_proximo()

    def test_animal_nao_cadastrado(self):
        with self.assertRaises(ValueError):
            self.registrar("Animal inexistente")

    def test_total_espera(self):
        self.registrar("Bella")
        self.registrar("Lili")
        self.registrar("Agnes", True)

        self.assertEqual(
            self.servico.total_espera_normal(), 2
        )

        self.assertEqual(
            self.servico.total_emergencias(), 1
        )

        self.assertEqual(
            self.servico.total_espera(), 3
        )


if __name__ == "__main__":
    unittest.main()
