
from estruturas.lista_encadeada import ListaEncadeada
from modelos.cadastro import Tutor, Animal


class ServicoCadastro:
    """Gerencia o cadastro de tutores e animais."""

    def __init__(self):
        self._tutores = ListaEncadeada()

    @staticmethod
    def normalizar_cpf(cpf):
        return "".join(
            caractere for caractere in cpf
            if caractere.isdigit()
        )

    def cadastrar_tutor(self, nome, cpf, telefone):
        nome = nome.strip()
        cpf = self.normalizar_cpf(cpf)
        telefone = telefone.strip()

        if not nome or not telefone:
            raise ValueError(
                "Nome e telefone são obrigatórios."
            )

        if len(cpf) != 11:
            raise ValueError(
                "O CPF deve possuir 11 dígitos."
            )

        if self.buscar_tutor(cpf) is not None:
            raise ValueError("CPF já cadastrado.")

        tutor = Tutor(nome, cpf, telefone)
        self._tutores.inserir(tutor)

        return tutor

    def buscar_tutor(self, cpf):
        cpf = self.normalizar_cpf(cpf)

        return self._tutores.buscar(
            lambda tutor: tutor.cpf == cpf
        )

    def remover_tutor(self, cpf):
        cpf = self.normalizar_cpf(cpf)

        tutor = self._tutores.remover(
            lambda tutor: tutor.cpf == cpf
        )

        if tutor is None:
            raise ValueError("Tutor não encontrado.")

        return tutor

    def cadastrar_animal(
        self, cpf, nome, especie, raca, idade
    ):
        tutor = self.buscar_tutor(cpf)

        if tutor is None:
            raise ValueError("Tutor não encontrado.")

        nome = nome.strip()
        especie = especie.strip()
        raca = raca.strip()

        if not nome or not especie or not raca:
            raise ValueError(
                "Preencha os dados do animal."
            )

        if idade < 0:
            raise ValueError("Idade inválida.")

        existente = tutor.animais.buscar(
            lambda animal:
            animal.nome.casefold() == nome.casefold()
        )

        if existente is not None:
            raise ValueError(
                "Animal já cadastrado para este tutor."
            )

        animal = Animal(nome, especie, raca, idade)
        tutor.animais.inserir(animal)

        return animal

    def buscar_animal(self, cpf, nome):
        tutor = self.buscar_tutor(cpf)

        if tutor is None:
            return None

        nome = nome.strip().casefold()

        return tutor.animais.buscar(
            lambda animal:
            animal.nome.casefold() == nome
        )

    def remover_animal(self, cpf, nome):
        tutor = self.buscar_tutor(cpf)

        if tutor is None:
            raise ValueError("Tutor não encontrado.")

        nome = nome.strip().casefold()

        animal = tutor.animais.remover(
            lambda animal:
            animal.nome.casefold() == nome
        )

        if animal is None:
            raise ValueError("Animal não encontrado.")

        return animal

    def listar_tutores(self):
        yield from self._tutores

    def listar_animais(self, cpf):
        tutor = self.buscar_tutor(cpf)

        if tutor is None:
            raise ValueError("Tutor não encontrado.")

        yield from tutor.animais

    def total_tutores(self):
        return len(self._tutores)

    def total_animais(self):
        total = 0

        for tutor in self._tutores:
            total += len(tutor.animais)

        return total
