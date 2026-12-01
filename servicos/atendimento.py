
from estruturas.fila import Fila
from estruturas.lista_encadeada import ListaEncadeada
from modelos.atendimento import Atendimento, Consultorio


class ServicoAtendimento:
    """Gerencia filas de espera e consultórios."""

    def __init__(self, cadastro, quantidade_consultorios=3):
        if quantidade_consultorios <= 0:
            raise ValueError(
                "A clínica precisa de consultórios."
            )

        self._cadastro = cadastro

        self._fila_normal = Fila()
        self._fila_emergencia = Fila()

        self._consultorios = ListaEncadeada()

        for numero in range(
            1, quantidade_consultorios + 1
        ):
            self._consultorios.inserir(
                Consultorio(numero)
            )

    def registrar_chegada(
        self, cpf, nome_animal, queixa,
        emergencia=False
    ):
        tutor = self._cadastro.buscar_tutor(cpf)

        animal = self._cadastro.buscar_animal(
            cpf, nome_animal
        )

        if tutor is None or animal is None:
            raise ValueError(
                "Tutor ou animal não encontrado."
            )

        if not queixa.strip():
            raise ValueError("Informe a queixa.")

        if self.possui_atendimento_ativo(animal):
            raise ValueError(
                "Animal já possui atendimento ativo."
            )

        atendimento = Atendimento(
            animal, tutor, queixa.strip(), emergencia
        )

        if emergencia:
            self._fila_emergencia.enfileirar(atendimento)
        else:
            self._fila_normal.enfileirar(atendimento)

        return atendimento

    def possui_atendimento_ativo(self, animal):
        for atendimento in self._fila_emergencia:
            if atendimento.animal is animal:
                return True

        for atendimento in self._fila_normal:
            if atendimento.animal is animal:
                return True

        for consultorio in self._consultorios:
            if not consultorio.esta_livre():
                if consultorio.atendimento.animal is animal:
                    return True

        return False

    def proximo_animal(self):
        if not self._fila_emergencia.esta_vazia():
            return self._fila_emergencia.consultar()

        return self._fila_normal.consultar()

    def buscar_consultorio(self, numero):
        return self._consultorios.buscar(
            lambda consultorio:
            consultorio.numero == numero
        )

    def buscar_consultorio_livre(self):
        return self._consultorios.buscar(
            lambda consultorio:
            consultorio.esta_livre()
        )

    def chamar_proximo(self):
        consultorio = self.buscar_consultorio_livre()

        if consultorio is None:
            raise ValueError(
                "Nenhum consultório disponível."
            )

        if self.proximo_animal() is None:
            raise ValueError("Não há animais na espera.")

        if not self._fila_emergencia.esta_vazia():
            atendimento = (
                self._fila_emergencia.desenfileirar()
            )
        else:
            atendimento = (
                self._fila_normal.desenfileirar()
            )

        consultorio.ocupar(atendimento)

        return consultorio

    def liberar_consultorio(self, numero):
        consultorio = self.buscar_consultorio(numero)

        if consultorio is None:
            raise ValueError(
                "Consultório não encontrado."
            )

        if consultorio.esta_livre():
            raise ValueError(
                "Consultório já está livre."
            )

        return consultorio.liberar()

    def listar_fila_normal(self):
        yield from self._fila_normal

    def listar_fila_emergencia(self):
        yield from self._fila_emergencia

    def listar_consultorios(self):
        yield from self._consultorios

    def total_espera_normal(self):
        return len(self._fila_normal)

    def total_emergencias(self):
        return len(self._fila_emergencia)

    def total_espera(self):
        return (
            len(self._fila_normal)
            + len(self._fila_emergencia)
        )

    def total_consultorios_livres(self):
        total = 0

        for consultorio in self._consultorios:
            if consultorio.esta_livre():
                total += 1

        return total
