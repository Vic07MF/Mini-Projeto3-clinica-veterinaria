
from datetime import datetime
from enum import Enum


class TipoExame(Enum):
    LABORATORIAL = "Laboratorial"
    IMAGEM = "Imagem"
    CARDIOLOGICO = "Cardiológico"
    CITOLOGICO = "Citológico"
    OUTROS = "Outros"


class EstadoExame(Enum):
    SOLICITADO = "Solicitado"
    REALIZADO = "Realizado"
    CANCELADO = "Cancelado"


class ExameComplementar:
    """Representa uma solicitação de exame complementar."""

    def __init__(
        self, numero, nome, tipo, justificativa=""
    ):
        self.numero = numero
        self.nome = nome
        self.tipo = tipo
        self.justificativa = justificativa
        self.estado = EstadoExame.SOLICITADO
        self.data_solicitacao = datetime.now()
        self.data_realizacao = None
        self.resultado = ""

    def registrar_resultado(self, resultado):
        if self.estado != EstadoExame.SOLICITADO:
            raise ValueError(
                "O exame não está aguardando realização."
            )

        if not resultado.strip():
            raise ValueError("Informe o resultado.")

        self.resultado = resultado.strip()
        self.estado = EstadoExame.REALIZADO
        self.data_realizacao = datetime.now()

    def cancelar(self):
        if self.estado != EstadoExame.SOLICITADO:
            raise ValueError(
                "Somente exames solicitados podem ser cancelados."
            )

        self.estado = EstadoExame.CANCELADO

    def __str__(self):
        return (
            f"{self.numero} - {self.nome} "
            f"({self.tipo.value}) - {self.estado.value}"
        )
