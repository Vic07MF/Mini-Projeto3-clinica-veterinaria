
from datetime import datetime
from decimal import Decimal, InvalidOperation

from estruturas.lista_encadeada import ListaEncadeada

from modelos.prontuario import (
    Prontuario,
    EstadoProntuario,
    MedicamentoProntuario,
    Procedimento
)


class ServicoProntuario:

    def __init__(self, estoque):
        self._estoque = estoque
        self._prontuarios = ListaEncadeada()
        self._proximo_numero = 1

    # PRONTUÁRIOS

    def abrir_prontuario(self, atendimento, veterinario):
        veterinario = veterinario.strip()

        if not veterinario:
            raise ValueError(
                "Informe o veterinário responsável."
            )

        existente = self._prontuarios.buscar(
            lambda p: p.atendimento is atendimento
        )

        if existente is not None:
            raise ValueError(
                "Atendimento já possui prontuário."
            )

        prontuario = Prontuario(
            self._proximo_numero,
            atendimento,
            veterinario
        )

        self._prontuarios.inserir(prontuario)
        self._proximo_numero += 1

        return prontuario

    def buscar_prontuario(self, numero):
        return self._prontuarios.buscar(
            lambda p: p.numero == numero
        )

    def obter_prontuario(self, numero):
        prontuario = self.buscar_prontuario(numero)

        if prontuario is None:
            raise ValueError(
                "Prontuário não encontrado."
            )

        return prontuario

    def _obter_aberto(self, numero):
        prontuario = self.obter_prontuario(numero)

        if not prontuario.esta_aberto():
            raise ValueError(
                "O prontuário não está aberto para edição."
            )

        return prontuario

    def listar_prontuarios(self):
        yield from self._prontuarios

    def listar_abertos(self):
        for prontuario in self._prontuarios:
            if prontuario.esta_aberto():
                yield prontuario

    def listar_aguardando_pagamento(self):
        for prontuario in self._prontuarios:
            if prontuario.recebeu_alta():
                yield prontuario

    def listar_fechados(self):
        for prontuario in self._prontuarios:
            if prontuario.esta_fechado():
                yield prontuario

    # MEDICAMENTOS

    def adicionar_medicamento(
        self, numero, codigo, quantidade
    ):
        prontuario = self._obter_aberto(numero)

        if type(quantidade) is not int or quantidade <= 0:
            raise ValueError("Quantidade inválida.")

        produto = self._estoque.buscar_produto(codigo)

        if produto is None:
            raise ValueError("Produto não encontrado.")

        existente = prontuario.medicamentos.buscar(
            lambda m: m.codigo == produto.codigo
        )

        quantidade_total = quantidade

        if existente is not None:
            quantidade_total += existente.quantidade

        valor = self._estoque.calcular_valor_consumo(
            produto.codigo,
            quantidade_total
        )

        if existente is not None:
            existente.quantidade = quantidade_total
            existente.valor_estimado = valor

            return existente

        medicamento = MedicamentoProntuario(
            produto.codigo,
            produto.nome,
            quantidade_total,
            valor
        )

        prontuario.medicamentos.inserir(medicamento)

        return medicamento

    def remover_medicamento(self, numero, codigo):
        prontuario = self._obter_aberto(numero)

        codigo = codigo.strip().upper()

        removido = prontuario.medicamentos.remover(
            lambda m: m.codigo == codigo
        )

        if removido is None:
            raise ValueError(
                "Medicamento não encontrado."
            )

        return removido

    def atualizar_quantidade_medicamento(
        self, numero, codigo, quantidade
    ):
        prontuario = self._obter_aberto(numero)

        if type(quantidade) is not int or quantidade <= 0:
            raise ValueError("Quantidade inválida.")

        codigo = codigo.strip().upper()

        medicamento = prontuario.medicamentos.buscar(
            lambda m: m.codigo == codigo
        )

        if medicamento is None:
            raise ValueError(
                "Medicamento não encontrado."
            )

        valor = self._estoque.calcular_valor_consumo(
            codigo, quantidade
        )

        medicamento.quantidade = quantidade
        medicamento.valor_estimado = valor

        return medicamento

    # PROCEDIMENTOS

    def adicionar_procedimento(
        self, numero, nome, valor
    ):
        prontuario = self._obter_aberto(numero)

        nome = nome.strip()

        if not nome:
            raise ValueError(
                "Informe o nome do procedimento."
            )

        try:
            valor = Decimal(str(valor))

            if not valor.is_finite() or valor < 0:
                raise ValueError("Valor inválido.")

            valor = valor.quantize(Decimal("0.01"))

        except (InvalidOperation, ValueError):
            raise ValueError("Valor inválido.")

        procedimento = Procedimento(
            prontuario.proximo_procedimento,
            nome,
            valor
        )

        prontuario.procedimentos.inserir(procedimento)
        prontuario.proximo_procedimento += 1

        return procedimento

    def remover_procedimento(
        self, numero, numero_procedimento
    ):
        prontuario = self._obter_aberto(numero)

        removido = prontuario.procedimentos.remover(
            lambda p: p.numero == numero_procedimento
        )

        if removido is None:
            raise ValueError(
                "Procedimento não encontrado."
            )

        return removido

    # ALTA

    def conceder_alta(self, numero, observacoes=""):
        prontuario = self._obter_aberto(numero)

        prontuario.observacoes_alta = observacoes.strip()
        prontuario.data_alta = datetime.now()
        prontuario.estado = EstadoProntuario.ALTA

        return prontuario

    def reabrir_prontuario(self, numero):
        prontuario = self.obter_prontuario(numero)

        if not prontuario.recebeu_alta():
            raise ValueError(
                "Somente prontuários em alta "
                "podem ser reabertos."
            )

        prontuario.estado = EstadoProntuario.ABERTO
        prontuario.data_alta = None
        prontuario.observacoes_alta = ""

        return prontuario

    # HISTÓRICO E INDICADORES

    def buscar_por_tutor(self, cpf):
        cpf = "".join(
            caractere
            for caractere in cpf
            if caractere.isdigit()
        )

        for prontuario in self._prontuarios:
            if prontuario.tutor.cpf == cpf:
                yield prontuario

    def buscar_por_animal(self, cpf, nome_animal):
        for prontuario in self.buscar_por_tutor(cpf):
            if (
                prontuario.animal.nome.casefold()
                == nome_animal.strip().casefold()
            ):
                yield prontuario

    def total_prontuarios(self):
        return len(self._prontuarios)

    def total_abertos(self):
        return sum(1 for p in self.listar_abertos())

    def total_aguardando_pagamento(self):
        return sum(
            1 for p in self.listar_aguardando_pagamento()
        )

    def total_fechados(self):
        return sum(1 for p in self.listar_fechados())
