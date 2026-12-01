
from estruturas.lista_encadeada import ListaEncadeada


class Animal:
    """Representa um animal cadastrado na clínica."""

    def __init__(self, nome, especie, raca, idade):
        self.nome = nome
        self.especie = especie
        self.raca = raca
        self.idade = idade

    def __str__(self):
        return f"{self.nome} - {self.especie}"


class Tutor:
    """Representa um tutor e sua lista de animais."""

    def __init__(self, nome, cpf, telefone):
        self.nome = nome
        self.cpf = cpf
        self.telefone = telefone
        self.animais = ListaEncadeada()

    def __str__(self):
        return f"{self.nome} - CPF: {self.cpf}"
