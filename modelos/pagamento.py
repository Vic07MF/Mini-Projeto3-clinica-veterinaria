
from datetime import datetime
from decimal import Decimal
from enum import Enum


class FormaPagamento(Enum):
    PIX = "PIX"
    CARTAO = "Cartão"
    DINHEIRO = "Dinheiro"


class Pagamento:

    def __init__(
        self,
        numero,
        prontuario,
        pagador,
        forma,
        parcelas
    ):
        self.numero = numero
        self.numero_prontuario = prontuario.numero

        self.nome_tutor = prontuario.tutor.nome
        self.cpf_tutor = prontuario.tutor.cpf
        self.nome_animal = prontuario.animal.nome

        self.pagador = pagador
        self.forma = forma
        self.parcelas = parcelas

        self.valor_medicamentos = (
            prontuario.valor_medicamentos()
        )

        self.valor_procedimentos = (
            prontuario.valor_procedimentos()
        )

        self.valor_total = (
            self.valor_medicamentos
            + self.valor_procedimentos
        )

        self.data_pagamento = datetime.now()

    def valor_parcela(self):
        return (
            self.valor_total / self.parcelas
        ).quantize(Decimal("0.01"))

    def __str__(self):
        return (
            f"Pagamento {self.numero:04d} - "
            f"{self.forma.value} - "
            f"R$ {self.valor_total:.2f}"
        )


class ConsumoPaciente:

    def __init__(self, prontuario, registro_estoque):
        self.numero_prontuario = prontuario.numero

        self.nome_tutor = prontuario.tutor.nome
        self.cpf_tutor = prontuario.tutor.cpf
        self.nome_animal = prontuario.animal.nome

        self.codigo_produto = (
            registro_estoque.codigo_produto
        )

        self.nome_produto = (
            registro_estoque.nome_produto
        )

        self.codigo_lote = registro_estoque.codigo_lote
        self.quantidade = registro_estoque.quantidade
        self.preco_unitario = registro_estoque.preco_unitario
        self.valor_total = registro_estoque.valor_total

        self.data_consumo = datetime.now()
