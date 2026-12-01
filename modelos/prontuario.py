
from datetime import datetime
from decimal import Decimal
from enum import Enum

from estruturas.lista_encadeada import ListaEncadeada


class EstadoProntuario(Enum):
    ABERTO = "Aberto"
    ALTA = "Alta"
    FECHADO = "Fechado"


class MedicamentoProntuario:

    def __init__(
        self, codigo, nome, quantidade, valor_estimado
    ):
        self.codigo = codigo
        self.nome = nome
        self.quantidade = quantidade
        self.valor_estimado = valor_estimado
        self.valor_final = None

    @property
    def valor_total(self):
        if self.valor_final is not None:
            return self.valor_final

        return self.valor_estimado


class Procedimento:

    def __init__(self, numero, nome, valor):
        self.numero = numero
        self.nome = nome
        self.valor = Decimal(str(valor))


class Prontuario:

    def __init__(self, numero, atendimento, veterinario):
        self.numero = numero
        self.atendimento = atendimento

        self.animal = atendimento.animal
        self.tutor = atendimento.tutor
        self.veterinario = veterinario
        self.diagnostico = atendimento.diagnostico

        self.data_abertura = datetime.now()
        self.data_alta = None
        self.data_fechamento = None

        self.estado = EstadoProntuario.ABERTO

        self.medicamentos = ListaEncadeada()
        self.procedimentos = ListaEncadeada()

        self.observacoes_alta = ""
        self.pagamento = None

        self.proximo_procedimento = 1

    def esta_aberto(self):
        return self.estado == EstadoProntuario.ABERTO

    def recebeu_alta(self):
        return self.estado == EstadoProntuario.ALTA

    def esta_fechado(self):
        return self.estado == EstadoProntuario.FECHADO

    def valor_medicamentos(self):
        return sum(
            (
                medicamento.valor_total
                for medicamento in self.medicamentos
            ),
            Decimal("0.00")
        )

    def valor_procedimentos(self):
        return sum(
            (
                procedimento.valor
                for procedimento in self.procedimentos
            ),
            Decimal("0.00")
        )

    def valor_total(self):
        return (
            self.valor_medicamentos()
            + self.valor_procedimentos()
        )

    def __str__(self):
        return (
            f"Prontuário {self.numero:04d} - "
            f"{self.animal.nome} - {self.estado.value}"
        )
