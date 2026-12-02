
import unittest

from decimal import Decimal

from servicos.clinica import Clinica
from servicos.dados_demo import carregar_dados_demo

from modelos.pagamento import FormaPagamento
from modelos.diagnostico import EstadoSaude


class TestClinica(unittest.TestCase):

    def setUp(self):
        self.c = Clinica(1)
        carregar_dados_demo(self.c)

    def iniciar(self):
        return self.c.iniciar_atendimento("Dra. Lucy")

    def test_nome_sistema(self):
        self.assertEqual(self.c.nome, "Beli")

    def test_dados_demo(self):
        self.assertEqual(
            self.c.cadastro.total_tutores(), 3
        )

        self.assertEqual(
            self.c.cadastro.total_animais(), 4
        )

    def test_prioridade_emergencia(self):
        proximo = self.c.indicar_proximo()

        self.assertEqual(
            proximo.animal.nome, "Nina"
        )

    def test_abertura_automatica_prontuario(self):
        consultorio, prontuario = self.iniciar()

        self.assertIs(
            prontuario.atendimento,
            consultorio.atendimento
        )

        self.assertTrue(prontuario.esta_aberto())

    def test_consultorio_ocupado(self):
        self.iniciar()

        self.assertIsNone(self.c.indicar_proximo())

        with self.assertRaises(ValueError):
            self.iniciar()

    def test_veterinario_vazio(self):
        with self.assertRaises(ValueError):
            self.c.iniciar_atendimento("")

        self.assertEqual(
            self.c.atendimento.total_espera(), 4
        )

    def test_buscar_prontuario_consultorio(self):
        consultorio, prontuario = self.iniciar()

        encontrado = (
            self.c.buscar_prontuario_consultorio(
                consultorio.numero
            )
        )

        self.assertIs(encontrado, prontuario)

    def test_remover_animal_na_fila(self):
        with self.assertRaises(ValueError):
            self.c.remover_animal(
                "11111111111", "Bella"
            )

    def test_remover_tutor_com_atendimento(self):
        with self.assertRaises(ValueError):
            self.c.remover_tutor("11111111111")

    def test_diagnostico_integrado(self):
        _, prontuario = self.iniciar()

        self.c.avaliar_estrutura(
            prontuario.numero,
            "RES01",
            EstadoSaude.ALTERADO
        )

        self.assertTrue(
            prontuario.diagnostico.possui_alteracoes()
        )

    def test_bloquear_diagnostico_apos_alta(self):
        _, prontuario = self.iniciar()

        self.c.conceder_alta(prontuario.numero)

        with self.assertRaises(ValueError):
            self.c.obter_diagnostico(
                prontuario.numero
            )

    def test_finalizar_sem_alta(self):
        consultorio, prontuario = self.iniciar()

        with self.assertRaises(ValueError):
            self.c.finalizar_atendimento(
                prontuario.numero,
                "Anna",
                FormaPagamento.PIX
            )

        self.assertFalse(consultorio.esta_livre())

    def test_finalizar_atendimento_completo(self):
        consultorio, prontuario = self.iniciar()

        self.c.adicionar_medicamento(
            prontuario.numero, "MED001", 2
        )

        self.c.adicionar_procedimento(
            prontuario.numero, "Consulta", 180
        )

        self.c.conceder_alta(prontuario.numero)

        pagamento = self.c.finalizar_atendimento(
            prontuario.numero,
            "Anna",
            FormaPagamento.PIX
        )

        self.assertEqual(
            pagamento.valor_total,
            Decimal("210.00")
        )

        self.assertTrue(consultorio.esta_livre())
        self.assertTrue(prontuario.esta_fechado())

    def test_proximo_apos_finalizacao(self):
        _, prontuario = self.iniciar()

        self.c.conceder_alta(prontuario.numero)

        self.c.finalizar_atendimento(
            prontuario.numero,
            "Anna",
            FormaPagamento.PIX
        )

        proximo = self.c.indicar_proximo()

        self.assertEqual(
            proximo.animal.nome, "Bella"
        )

    def test_indicadores(self):
        dados = self.c.indicadores()

        self.assertEqual(dados["tutores"], 3)
        self.assertEqual(dados["animais"], 4)
        self.assertEqual(dados["total_espera"], 4)
        self.assertEqual(dados["emergencias"], 1)
        self.assertEqual(dados["produtos"], 7)
        self.assertEqual(dados["alertas_estoque"], 2)

    def test_impedir_dados_demo_duplicados(self):
        with self.assertRaises(ValueError):
            carregar_dados_demo(self.c)


if __name__ == "__main__":
    unittest.main()
