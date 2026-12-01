
from datetime import datetime
from servicos.diagnostico import ServicoDiagnostico

class Atendimento:
    """Representa a chegada de um animal na clínica."""

    def __init__(
        self, animal, tutor, queixa, emergencia=False
    ):
        self.animal = animal
        self.tutor = tutor
        self.queixa = queixa
        self.emergencia = emergencia
        self.data_chegada = datetime.now()
        self.diagnostico = ServicoDiagnostico()

    @property
    def prioridade(self):
        if self.emergencia:
            return "Emergência"

        return "Normal"


class Consultorio:
    """Representa um consultório na clínica."""

    def __init__(self, numero):
        self.numero = numero
        self.atendimento = None

    def esta_livre(self):
        return self.atendimento is None

    def ocupar(self, atendimento):
        if not self.esta_livre():
            raise ValueError("Consultório ocupado.")

        self.atendimento = atendimento

    def liberar(self):
        atendimento = self.atendimento
        self.atendimento = None

        return atendimento
