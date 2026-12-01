
from datetime import date, datetime
from enum import Enum
from decimal import Decimal

from estruturas.fila import Fila


class CategoriaProduto(Enum):
    MEDICAMENTO = "Medicamento"
    VACINA = "Vacina"
    MATERIAL = "Material"
    OUTROS = "Outros"


class Lote:
    """Representa uma aquisição de um produto."""

    def __init__(
        self,
        codigo,
        fornecedor,
        preco_compra,
        preco_venda,
        data_compra,
        data_validade,
        quantidade
    ):
        self.codigo = codigo
        self.fornecedor = fornecedor
        self.preco_compra = Decimal(str(preco_compra))
        self.preco_venda = Decimal(str(preco_venda))
        self.data_compra = data_compra
        self.data_validade = data_validade
        self.quantidade = quantidade

    def esta_vencido(self, referencia=None):
        if referencia is None:
            referencia = date.today()

        if self.data_validade is None:
            return False

        return self.data_validade < referencia

    def valor_em_estoque(self):
        return self.preco_compra * self.quantidade

    def __str__(self):
        return (
            f"{self.codigo} - "
            f"{self.quantidade} unidades"
        )


class Produto:
    """Produto que possui uma fila de lotes."""

    def __init__(
        self, codigo, nome, categoria, estoque_minimo
    ):
        self.codigo = codigo
        self.nome = nome
        self.categoria = categoria
        self.estoque_minimo = estoque_minimo

        self.lotes = Fila()

    def quantidade_total(self):
        return sum(
            lote.quantidade
            for lote in self.lotes
        )

    def quantidade_disponivel(self, referencia=None):
        return sum(
            lote.quantidade
            for lote in self.lotes
            if not lote.esta_vencido(referencia)
        )

    def estoque_baixo(self, referencia=None):
        return (
            self.quantidade_disponivel(referencia)
            < self.estoque_minimo
        )

    def total_lotes(self):
        return len(self.lotes)

    def valor_em_estoque(self):
        return sum(
            (
                lote.valor_em_estoque()
                for lote in self.lotes
            ),
            Decimal("0.00")
        )

    def __str__(self):
        return f"{self.codigo} - {self.nome}"


class RegistroPerda:
    """Registra unidades descartadas do estoque."""

    def __init__(self, produto, lote, quantidade, motivo):
        self.codigo_produto = produto.codigo
        self.nome_produto = produto.nome
        self.codigo_lote = lote.codigo
        self.quantidade = quantidade
        self.motivo = motivo
        self.preco_compra = lote.preco_compra
        self.valor_perda = lote.preco_compra * quantidade
        self.data_registro = datetime.now()


class RegistroConsumo:
    """Representa a saída de unidades de um lote."""

    def __init__(self, produto, lote, quantidade):
        self.codigo_produto = produto.codigo
        self.nome_produto = produto.nome
        self.codigo_lote = lote.codigo
        self.quantidade = quantidade
        self.preco_unitario = lote.preco_venda
        self.valor_total = lote.preco_venda * quantidade
        self.data_registro = datetime.now()


class RegistroAjuste:
    """Registra uma correção de inventário."""

    def __init__(
        self, produto, lote, anterior, nova, motivo
    ):
        self.codigo_produto = produto.codigo
        self.codigo_lote = lote.codigo
        self.quantidade_anterior = anterior
        self.quantidade_nova = nova
        self.diferenca = nova - anterior
        self.motivo = motivo
        self.data_registro = datetime.now()
