
from enum import Enum


class EstadoSaude(Enum):
    NAO_AVALIADO = "Não avaliado"
    SAUDAVEL = "Saudável"
    ALTERADO = "Alterado"


class EstruturaAnatomica:
    """Representa uma estrutura avaliada no exame físico."""

    def __init__(self, nome, codigo=None):
        self.nome = nome
        self.codigo = codigo
        self.estado = EstadoSaude.NAO_AVALIADO
        self.observacao = ""

    def marcar_alterado(self):
        self.estado = EstadoSaude.ALTERADO

    def marcar_saudavel(self):
        self.estado = EstadoSaude.SAUDAVEL

    def marcar_nao_avaliado(self):
        self.estado = EstadoSaude.NAO_AVALIADO

    def esta_alterado(self):
        return self.estado == EstadoSaude.ALTERADO

    def registrar_observacao(self, observacao):
        self.observacao = observacao.strip()

    def __str__(self):
        identificacao = self.nome

        if self.codigo is not None:
            identificacao += f" [{self.codigo}]"

        return f"{identificacao} - {self.estado.value}"


class ParametrosClinicos:
    """Armazena os parâmetros medidos durante a consulta."""

    def __init__(self):
        self.peso = None
        self.temperatura = None
        self.frequencia_cardiaca = None
        self.frequencia_respiratoria = None
        self.preenchimento_capilar = None

    def atualizar(
        self,
        peso=None,
        temperatura=None,
        frequencia_cardiaca=None,
        frequencia_respiratoria=None,
        preenchimento_capilar=None
    ):
        valores = (
            peso,
            temperatura,
            frequencia_cardiaca,
            frequencia_respiratoria,
            preenchimento_capilar
        )

        for valor in valores:
            if valor is not None and valor <= 0:
                raise ValueError(
                    "Os parâmetros devem ser positivos."
                )

        self.peso = peso
        self.temperatura = temperatura
        self.frequencia_cardiaca = frequencia_cardiaca
        self.frequencia_respiratoria = frequencia_respiratoria
        self.preenchimento_capilar = preenchimento_capilar
