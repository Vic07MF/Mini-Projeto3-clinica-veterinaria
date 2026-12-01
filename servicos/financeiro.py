
from datetime import datetime
from decimal import Decimal

from estruturas.lista_encadeada import ListaEncadeada

from modelos.prontuario import EstadoProntuario

from modelos.pagamento import (
    Pagamento,
    FormaPagamento,
    ConsumoPaciente
)


class ServicoFinanceiro:

    def __init__(self, estoque, prontuarios):
        self._estoque = estoque
        self._prontuarios = prontuarios

        self._pagamentos = ListaEncadeada()
        self._consumos = ListaEncadeada()

        self._proximo_pagamento = 1

    # VALIDAÇÕES

    def _validar_pagamento(self, pagador, forma, parcelas):
        if not pagador.strip():
            raise ValueError("Informe o pagador.")

        if not isinstance(forma, FormaPagamento):
            raise ValueError(
                "Forma de pagamento inválida."
            )

        if type(parcelas) is not int or parcelas < 1:
            raise ValueError(
                "Número de parcelas inválido."
            )

        if forma != FormaPagamento.CARTAO and parcelas != 1:
            raise ValueError(
                "Somente cartão permite parcelamento."
            )

    # SIMULAÇÃO

    def calcular_valor_atualizado(self, numero):
        prontuario = self._prontuarios.obter_prontuario(
            numero
        )

        if prontuario.esta_fechado():
            return prontuario.valor_total()

        total_medicamentos = Decimal("0.00")

        for medicamento in prontuario.medicamentos:
            total_medicamentos += (
                self._estoque.calcular_valor_consumo(
                    medicamento.codigo,
                    medicamento.quantidade
                )
            )

        return (
            total_medicamentos
            + prontuario.valor_procedimentos()
        )

    # FECHAMENTO

    def fechar_prontuario(
        self,
        numero,
        pagador,
        forma,
        parcelas=1
    ):
        prontuario = self._prontuarios.obter_prontuario(
            numero
        )

        if not prontuario.recebeu_alta():
            raise ValueError(
                "O prontuário precisa receber alta "
                "antes do fechamento."
            )

        self._validar_pagamento(
            pagador, forma, parcelas
        )

        # Valida todos os medicamentos antes da baixa.
        self.calcular_valor_atualizado(numero)

        # Consome os lotes respeitando a ordem FIFO.
        for medicamento in prontuario.medicamentos:

            registros = self._estoque.consumir_produto(
                medicamento.codigo,
                medicamento.quantidade
            )

            valor_final = Decimal("0.00")

            for registro in registros:
                consumo = ConsumoPaciente(
                    prontuario,
                    registro
                )

                self._consumos.inserir(consumo)
                valor_final += registro.valor_total

            medicamento.valor_final = valor_final

        # Registra o pagamento.
        pagamento = Pagamento(
            self._proximo_pagamento,
            prontuario,
            pagador.strip(),
            forma,
            parcelas
        )

        self._pagamentos.inserir(pagamento)
        self._proximo_pagamento += 1

        # Finaliza o prontuário.
        prontuario.pagamento = pagamento
        prontuario.data_fechamento = datetime.now()
        prontuario.estado = EstadoProntuario.FECHADO

        return pagamento

    # PAGAMENTOS

    def buscar_pagamento(self, numero):
        return self._pagamentos.buscar(
            lambda p: p.numero == numero
        )

    def buscar_por_prontuario(self, numero):
        return self._pagamentos.buscar(
            lambda p: p.numero_prontuario == numero
        )

    def listar_pagamentos(self):
        yield from self._pagamentos

    def total_pagamentos(self):
        return len(self._pagamentos)

    def receita_total(self):
        return sum(
            (p.valor_total for p in self._pagamentos),
            Decimal("0.00")
        )

    def receita_medicamentos(self):
        return sum(
            (
                p.valor_medicamentos
                for p in self._pagamentos
            ),
            Decimal("0.00")
        )

    def receita_procedimentos(self):
        return sum(
            (
                p.valor_procedimentos
                for p in self._pagamentos
            ),
            Decimal("0.00")
        )

    def receita_por_forma(self, forma):
        return sum(
            (
                p.valor_total
                for p in self._pagamentos
                if p.forma == forma
            ),
            Decimal("0.00")
        )

    # HISTÓRICO DE CONSUMO

    def listar_consumos(self):
        yield from self._consumos

    def consumos_por_prontuario(self, numero):
        for consumo in self._consumos:
            if consumo.numero_prontuario == numero:
                yield consumo

    def consumos_por_tutor(self, cpf):
        cpf = "".join(
            c for c in cpf if c.isdigit()
        )

        for consumo in self._consumos:
            if consumo.cpf_tutor == cpf:
                yield consumo

    def consumos_por_animal(self, cpf, nome):
        for consumo in self.consumos_por_tutor(cpf):
            if (
                consumo.nome_animal.casefold()
                == nome.strip().casefold()
            ):
                yield consumo

    def total_unidades_consumidas(self):
        return sum(
            c.quantidade for c in self._consumos
        )
