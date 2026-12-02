
import unittest

from datetime import date, timedelta
from decimal import Decimal

from servicos.estoque import ServicoEstoque
from modelos.estoque import CategoriaProduto


class TestEstoque(unittest.TestCase):

    def setUp(self):
        self.e = ServicoEstoque()
        self.hoje = date.today()

        self.produto = self.e.cadastrar_produto(
            "MED001",
            "Medicamento teste",
            CategoriaProduto.MEDICAMENTO,
            5
        )

    def adicionar_lote(
        self,
        quantidade=10,
        dias_compra=10,
        dias_validade=90,
        preco_compra=5,
        preco_venda=10
    ):
        return self.e.adicionar_lote(
            "MED001",
            "Fornecedor teste",
            preco_compra,
            preco_venda,
            self.hoje - timedelta(days=dias_compra),
            self.hoje + timedelta(days=dias_validade),
            quantidade
        )

    def test_cadastrar_produto(self):
        self.assertEqual(self.e.total_produtos(), 1)

    def test_produto_duplicado(self):
        with self.assertRaises(ValueError):
            self.e.cadastrar_produto(
                "MED001",
                "Outro medicamento",
                CategoriaProduto.MEDICAMENTO
            )

    def test_buscar_produto(self):
        self.assertIs(
            self.e.buscar_produto("med001"),
            self.produto
        )

    def test_produto_inexistente(self):
        self.assertIsNone(
            self.e.buscar_produto("XYZ")
        )

    def test_adicionar_lote(self):
        self.adicionar_lote()

        self.assertEqual(
            self.produto.quantidade_total(), 10
        )

    def test_multiplos_lotes(self):
        self.adicionar_lote(10)
        self.adicionar_lote(20)

        self.assertEqual(
            self.produto.quantidade_total(), 30
        )

        self.assertEqual(
            self.produto.total_lotes(), 2
        )

    def test_lotes_em_ordem_cronologica(self):
        recente = self.adicionar_lote(dias_compra=5)
        antigo = self.adicionar_lote(dias_compra=20)

        self.assertIs(
            self.produto.lotes.consultar(),
            antigo
        )

    def test_consumo_fifo(self):
        primeiro = self.adicionar_lote(
            10, dias_compra=20
        )

        segundo = self.adicionar_lote(
            20, dias_compra=10
        )

        registros = self.e.consumir_produto(
            "MED001", 12
        )

        registros = list(registros)

        self.assertEqual(
            registros[0].codigo_lote,
            primeiro.codigo
        )

        self.assertEqual(registros[0].quantidade, 10)
        self.assertEqual(registros[1].quantidade, 2)
        self.assertEqual(segundo.quantidade, 18)

    def test_consumo_parcial(self):
        lote = self.adicionar_lote(10)

        self.e.consumir_produto("MED001", 3)

        self.assertEqual(lote.quantidade, 7)

    def test_consumo_total(self):
        self.adicionar_lote(10)

        self.e.consumir_produto("MED001", 10)

        self.assertTrue(
            self.produto.lotes.esta_vazia()
        )

    def test_estoque_insuficiente(self):
        self.adicionar_lote(10)

        with self.assertRaises(ValueError):
            self.e.consumir_produto("MED001", 15)

        self.assertEqual(
            self.produto.quantidade_total(), 10
        )

    def test_calcular_valor_sem_baixa(self):
        self.adicionar_lote(
            10, dias_compra=20, preco_venda=10
        )

        self.adicionar_lote(
            10, dias_compra=10, preco_venda=15
        )

        valor = self.e.calcular_valor_consumo(
            "MED001", 12
        )

        self.assertEqual(valor, Decimal("130.00"))

        self.assertEqual(
            self.produto.quantidade_total(), 20
        )

    def test_descarte_vencido(self):
        self.adicionar_lote(
            10, dias_validade=-1
        )

        descartados = self.e.descartar_vencidos()

        self.assertEqual(descartados, 10)

        self.assertEqual(
            self.produto.quantidade_total(), 0
        )

    def test_registro_perda(self):
        self.adicionar_lote(
            10,
            dias_validade=-1,
            preco_compra=5
        )

        self.e.descartar_vencidos()

        self.assertEqual(
            self.e.valor_total_perdas(),
            Decimal("50.00")
        )

    def test_vencido_fora_do_inicio(self):
        valido = self.adicionar_lote(
            10,
            dias_compra=20,
            dias_validade=90
        )

        self.adicionar_lote(
            5,
            dias_compra=10,
            dias_validade=-1
        )

        self.e.descartar_vencidos()

        self.assertEqual(
            self.produto.total_lotes(), 1
        )

        self.assertIs(
            self.produto.lotes.consultar(),
            valido
        )

    def test_consumo_ignora_vencidos(self):
        self.adicionar_lote(
            10,
            dias_compra=20,
            dias_validade=-1
        )

        valido = self.adicionar_lote(
            10, dias_compra=10
        )

        self.e.consumir_produto("MED001", 3)

        self.assertEqual(valido.quantidade, 7)

        self.assertEqual(
            self.produto.total_lotes(), 1
        )

    def test_ajuste_positivo(self):
        lote = self.adicionar_lote(10)

        self.e.ajustar_inventario(
            "MED001",
            lote.codigo,
            15,
            "Correção de contagem"
        )

        self.assertEqual(lote.quantidade, 15)

    def test_ajuste_negativo(self):
        lote = self.adicionar_lote(10)

        self.e.ajustar_inventario(
            "MED001",
            lote.codigo,
            7,
            "Unidades danificadas"
        )

        self.assertEqual(lote.quantidade, 7)

        self.assertEqual(
            self.e.valor_total_perdas(),
            Decimal("15.00")
        )

    def test_ajuste_para_zero(self):
        lote = self.adicionar_lote(10)

        self.e.ajustar_inventario(
            "MED001",
            lote.codigo,
            0,
            "Correção de inventário"
        )

        self.assertTrue(
            self.produto.lotes.esta_vazia()
        )

    def test_alerta_estoque_minimo(self):
        self.adicionar_lote(3)

        self.assertTrue(
            self.produto.estoque_baixo()
        )

        self.assertEqual(self.e.total_alertas(), 1)

    def test_estoque_igual_ao_minimo(self):
        self.adicionar_lote(5)

        self.assertFalse(
            self.produto.estoque_baixo()
        )

    def test_atualizar_minimo(self):
        self.adicionar_lote(10)

        self.e.atualizar_estoque_minimo(
            "MED001", 15
        )

        self.assertTrue(
            self.produto.estoque_baixo()
        )

    def test_quantidade_invalida(self):
        with self.assertRaises(ValueError):
            self.adicionar_lote(-5)

    def test_preco_invalido(self):
        with self.assertRaises(ValueError):
            self.adicionar_lote(preco_compra=-10)

    def test_validade_obrigatoria(self):
        with self.assertRaises(ValueError):
            self.e.adicionar_lote(
                "MED001",
                "Fornecedor",
                5,
                10,
                self.hoje,
                None,
                10
            )

    def test_material_sem_validade(self):
        produto = self.e.cadastrar_produto(
            "MAT001",
            "Material teste",
            CategoriaProduto.MATERIAL
        )

        self.e.adicionar_lote(
            "MAT001",
            "Fornecedor",
            5,
            10,
            self.hoje,
            None,
            10
        )

        self.assertEqual(
            produto.quantidade_disponivel(), 10
        )

    def test_historico_consumo(self):
        self.adicionar_lote(10)

        self.e.consumir_produto("MED001", 3)

        registros = list(self.e.listar_consumos())

        self.assertEqual(len(registros), 1)
        self.assertEqual(registros[0].quantidade, 3)

    def test_historico_ajuste(self):
        lote = self.adicionar_lote(10)

        self.e.ajustar_inventario(
            "MED001",
            lote.codigo,
            12,
            "Correção"
        )

        ajustes = list(self.e.listar_ajustes())

        self.assertEqual(len(ajustes), 1)
        self.assertEqual(ajustes[0].diferenca, 2)

    def test_valor_total_estoque(self):
        self.adicionar_lote(10, preco_compra=5)

        self.assertEqual(
            self.e.valor_total_estoque(),
            Decimal("50.00")
        )


if __name__ == "__main__":
    unittest.main()
