
import unittest

from datetime import date, timedelta
from decimal import Decimal

from modelos.cadastro import Tutor, Animal
from modelos.atendimento import Atendimento
from modelos.estoque import CategoriaProduto
from modelos.prontuario import EstadoProntuario
from modelos.pagamento import FormaPagamento

from servicos.estoque import ServicoEstoque
from servicos.prontuario import ServicoProntuario
from servicos.financeiro import ServicoFinanceiro


class TestProntuarioFinanceiro(unittest.TestCase):

    def setUp(self):
        self.e = ServicoEstoque()
        self.p = ServicoProntuario(self.e)
        self.f = ServicoFinanceiro(self.e, self.p)

        self.tutor = Tutor(
            "Mariana", "12345678901", "19999999999"
        )

        self.animal = Animal(
            "Bella", "Canina", "SRD", 6
        )

        self.atendimento = Atendimento(
            self.animal, self.tutor, "Desconforto"
        )

        self.produto = self.e.cadastrar_produto(
            "MED001",
            "Medicamento teste",
            CategoriaProduto.MEDICAMENTO,
            5
        )

        hoje = date.today()

        self.e.adicionar_lote(
            "MED001",
            "Fornecedor A",
            5, 10,
            hoje - timedelta(days=20),
            hoje + timedelta(days=90),
            2
        )

        self.e.adicionar_lote(
            "MED001",
            "Fornecedor B",
            8, 15,
            hoje - timedelta(days=10),
            hoje + timedelta(days=90),
            10
        )

        self.prontuario = self.p.abrir_prontuario(
            self.atendimento, "Dra. Ana"
        )

        self.numero = self.prontuario.numero

    def adicionar_medicamento(self, quantidade=3):
        return self.p.adicionar_medicamento(
            self.numero, "MED001", quantidade
        )

    def finalizar(self, forma=FormaPagamento.PIX, parcelas=1):
        self.p.conceder_alta(self.numero)

        return self.f.fechar_prontuario(
            self.numero,
            "Mariana",
            forma,
            parcelas
        )

    def test_abertura(self):
        self.assertTrue(self.prontuario.esta_aberto())

    def test_prontuario_duplicado(self):
        with self.assertRaises(ValueError):
            self.p.abrir_prontuario(
                self.atendimento, "Dra. Ana"
            )

    def test_diagnostico_compartilhado(self):
        self.assertIs(
            self.prontuario.diagnostico,
            self.atendimento.diagnostico
        )

    def test_buscar_prontuario(self):
        self.assertIs(
            self.p.buscar_prontuario(self.numero),
            self.prontuario
        )

    def test_adicionar_medicamento(self):
        self.adicionar_medicamento()

        self.assertEqual(
            self.prontuario.valor_medicamentos(),
            Decimal("35.00")
        )

    def test_medicamento_repetido(self):
        self.adicionar_medicamento(2)
        self.adicionar_medicamento(1)

        self.assertEqual(
            len(self.prontuario.medicamentos), 1
        )

        self.assertEqual(
            self.prontuario.valor_medicamentos(),
            Decimal("35.00")
        )

    def test_adicionar_sem_baixa(self):
        self.adicionar_medicamento()

        self.assertEqual(
            self.produto.quantidade_total(), 12
        )

    def test_medicamento_insuficiente(self):
        with self.assertRaises(ValueError):
            self.adicionar_medicamento(20)

    def test_remover_medicamento(self):
        self.adicionar_medicamento()

        self.p.remover_medicamento(
            self.numero, "MED001"
        )

        self.assertEqual(
            len(self.prontuario.medicamentos), 0
        )

    def test_atualizar_quantidade(self):
        self.adicionar_medicamento()

        self.p.atualizar_quantidade_medicamento(
            self.numero, "MED001", 2
        )

        self.assertEqual(
            self.prontuario.valor_medicamentos(),
            Decimal("20.00")
        )

    def test_adicionar_procedimento(self):
        self.p.adicionar_procedimento(
            self.numero, "Consulta", 120
        )

        self.assertEqual(
            self.prontuario.valor_procedimentos(),
            Decimal("120.00")
        )

    def test_remover_procedimento(self):
        procedimento = self.p.adicionar_procedimento(
            self.numero, "Consulta", 120
        )

        self.p.remover_procedimento(
            self.numero, procedimento.numero
        )

        self.assertEqual(
            len(self.prontuario.procedimentos), 0
        )

    def test_procedimento_valor_invalido(self):
        with self.assertRaises(ValueError):
            self.p.adicionar_procedimento(
                self.numero, "Consulta", -100
            )

    def test_conceder_alta(self):
        self.p.conceder_alta(self.numero)

        self.assertTrue(self.prontuario.recebeu_alta())

    def test_edicao_apos_alta(self):
        self.p.conceder_alta(self.numero)

        with self.assertRaises(ValueError):
            self.adicionar_medicamento()

    def test_reabrir_apos_alta(self):
        self.p.conceder_alta(self.numero)
        self.p.reabrir_prontuario(self.numero)

        self.assertTrue(self.prontuario.esta_aberto())

    def test_fechar_sem_alta(self):
        with self.assertRaises(ValueError):
            self.f.fechar_prontuario(
                self.numero,
                "Mariana",
                FormaPagamento.PIX
            )

    def test_pagamento_pix(self):
        self.adicionar_medicamento()

        pagamento = self.finalizar()

        self.assertEqual(
            pagamento.valor_total,
            Decimal("35.00")
        )

        self.assertTrue(
            self.prontuario.esta_fechado()
        )

    def test_pagamento_cartao(self):
        self.p.adicionar_procedimento(
            self.numero, "Consulta", 120
        )

        pagamento = self.finalizar(
            FormaPagamento.CARTAO, 3
        )

        self.assertEqual(
            pagamento.valor_parcela(),
            Decimal("40.00")
        )

    def test_pagamento_dinheiro(self):
        pagamento = self.finalizar(
            FormaPagamento.DINHEIRO
        )

        self.assertEqual(
            pagamento.forma,
            FormaPagamento.DINHEIRO
        )

    def test_pix_parcelado_invalido(self):
        self.p.conceder_alta(self.numero)

        with self.assertRaises(ValueError):
            self.f.fechar_prontuario(
                self.numero,
                "Mariana",
                FormaPagamento.PIX,
                3
            )

    def test_baixa_no_fechamento(self):
        self.adicionar_medicamento()
        self.finalizar()

        self.assertEqual(
            self.produto.quantidade_total(), 9
        )

    def test_consumo_fifo(self):
        self.adicionar_medicamento()
        self.finalizar()

        consumos = list(self.f.listar_consumos())

        self.assertEqual(len(consumos), 2)
        self.assertEqual(consumos[0].quantidade, 2)
        self.assertEqual(consumos[1].quantidade, 1)

    def test_historico_animal(self):
        self.adicionar_medicamento()
        self.finalizar()

        consumos = list(
            self.f.consumos_por_animal(
                self.tutor.cpf, "Bella"
            )
        )

        self.assertEqual(len(consumos), 2)

    def test_receita_total(self):
        self.adicionar_medicamento()

        self.p.adicionar_procedimento(
            self.numero, "Consulta", 120
        )

        self.finalizar()

        self.assertEqual(
            self.f.receita_total(),
            Decimal("155.00")
        )

    def test_pagamento_duplicado(self):
        self.finalizar()

        with self.assertRaises(ValueError):
            self.f.fechar_prontuario(
                self.numero,
                "Mariana",
                FormaPagamento.PIX
            )

    def test_reabrir_fechado(self):
        self.finalizar()

        with self.assertRaises(ValueError):
            self.p.reabrir_prontuario(self.numero)

    def test_estoque_alterado_antes_fechamento(self):
        self.adicionar_medicamento(10)

        self.e.consumir_produto("MED001", 5)

        self.p.conceder_alta(self.numero)

        with self.assertRaises(ValueError):
            self.f.fechar_prontuario(
                self.numero,
                "Mariana",
                FormaPagamento.PIX
            )

        self.assertEqual(
            self.produto.quantidade_total(), 7
        )

        self.assertEqual(
            self.f.total_pagamentos(), 0
        )

        self.assertTrue(
            self.prontuario.recebeu_alta()
        )

    def test_buscar_pagamento_por_prontuario(self):
        pagamento = self.finalizar()

        self.assertIs(
            self.f.buscar_por_prontuario(self.numero),
            pagamento
        )


if __name__ == "__main__":
    unittest.main()
