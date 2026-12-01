
from servicos.cadastro import ServicoCadastro
from servicos.atendimento import ServicoAtendimento
from servicos.estoque import ServicoEstoque
from servicos.prontuario import ServicoProntuario
from servicos.financeiro import ServicoFinanceiro


class Clinica:
    """Centraliza as operações do sistema Beli."""

    def __init__(self, quantidade_consultorios=3):
        self.nome = "Beli"

        self.cadastro = ServicoCadastro()

        self.atendimento = ServicoAtendimento(
            self.cadastro,
            quantidade_consultorios
        )

        self.estoque = ServicoEstoque()

        self.prontuarios = ServicoProntuario(
            self.estoque
        )

        self.financeiro = ServicoFinanceiro(
            self.estoque,
            self.prontuarios
        )

    # CADASTRO

    def cadastrar_tutor(self, nome, cpf, telefone):
        return self.cadastro.cadastrar_tutor(
            nome, cpf, telefone
        )

    def cadastrar_animal(
        self, cpf, nome, especie, raca, idade
    ):
        return self.cadastro.cadastrar_animal(
            cpf, nome, especie, raca, idade
        )

    def remover_tutor(self, cpf):
        tutor = self.cadastro.buscar_tutor(cpf)

        if tutor is None:
            raise ValueError("Tutor não encontrado.")

        for animal in tutor.animais:
            if self.atendimento.possui_atendimento_ativo(
                animal
            ):
                raise ValueError(
                    "O tutor possui animais em atendimento."
                )

        return self.cadastro.remover_tutor(cpf)

    def remover_animal(self, cpf, nome):
        animal = self.cadastro.buscar_animal(cpf, nome)

        if animal is None:
            raise ValueError("Animal não encontrado.")

        if self.atendimento.possui_atendimento_ativo(
            animal
        ):
            raise ValueError(
                "O animal possui atendimento ativo."
            )

        return self.cadastro.remover_animal(cpf, nome)

    # CHEGADA E ATENDIMENTO

    def registrar_chegada(
        self,
        cpf,
        nome_animal,
        queixa,
        emergencia=False
    ):
        return self.atendimento.registrar_chegada(
            cpf,
            nome_animal,
            queixa,
            emergencia
        )

    def indicar_proximo(self):
        if self.atendimento.buscar_consultorio_livre() is None:
            return None

        return self.atendimento.proximo_animal()

    def iniciar_atendimento(self, veterinario):
        veterinario = veterinario.strip()

        if not veterinario:
            raise ValueError(
                "Informe o veterinário responsável."
            )

        consultorio = self.atendimento.chamar_proximo()

        prontuario = self.prontuarios.abrir_prontuario(
            consultorio.atendimento,
            veterinario
        )

        return consultorio, prontuario

    def buscar_prontuario_consultorio(self, numero):
        consultorio = self.atendimento.buscar_consultorio(
            numero
        )

        if consultorio is None:
            raise ValueError(
                "Consultório não encontrado."
            )

        if consultorio.esta_livre():
            return None

        for prontuario in self.prontuarios.listar_prontuarios():
            if prontuario.atendimento is consultorio.atendimento:
                return prontuario

        return None

    # DIAGNÓSTICO

    def obter_diagnostico(self, numero):
        prontuario = self.prontuarios.obter_prontuario(
            numero
        )

        if not prontuario.esta_aberto():
            raise ValueError(
                "O diagnóstico não está disponível "
                "para edição."
            )

        return prontuario.diagnostico

    def avaliar_estrutura(
        self,
        numero,
        identificador,
        estado,
        observacao=None
    ):
        diagnostico = self.obter_diagnostico(numero)

        return diagnostico.avaliar_estrutura(
            identificador,
            estado,
            observacao
        )

    # PRONTUÁRIO

    def adicionar_medicamento(
        self, numero, codigo, quantidade
    ):
        return self.prontuarios.adicionar_medicamento(
            numero, codigo, quantidade
        )

    def remover_medicamento(self, numero, codigo):
        return self.prontuarios.remover_medicamento(
            numero, codigo
        )

    def adicionar_procedimento(
        self, numero, nome, valor
    ):
        return self.prontuarios.adicionar_procedimento(
            numero, nome, valor
        )

    def remover_procedimento(
        self, numero, numero_procedimento
    ):
        return self.prontuarios.remover_procedimento(
            numero, numero_procedimento
        )

    def conceder_alta(self, numero, observacoes=""):
        return self.prontuarios.conceder_alta(
            numero, observacoes
        )

    # PAGAMENTO E FINALIZAÇÃO

    def finalizar_atendimento(
        self,
        numero,
        pagador,
        forma,
        parcelas=1
    ):
        prontuario = self.prontuarios.obter_prontuario(
            numero
        )

        consultorio = None

        for atual in self.atendimento.listar_consultorios():
            if atual.atendimento is prontuario.atendimento:
                consultorio = atual
                break

        if consultorio is None:
            raise ValueError(
                "Atendimento não está em um consultório."
            )

        pagamento = self.financeiro.fechar_prontuario(
            numero,
            pagador,
            forma,
            parcelas
        )

        self.atendimento.liberar_consultorio(
            consultorio.numero
        )

        return pagamento

    # MANUTENÇÃO DO ESTOQUE

    def verificar_estoque(self):
        return self.estoque.descartar_vencidos()

    # INDICADORES DO DASHBOARD

    def total_consultorios_ocupados(self):
        return sum(
            1
            for consultorio
            in self.atendimento.listar_consultorios()
            if not consultorio.esta_livre()
        )

    def indicadores(self):
        self.verificar_estoque()

        return {
            "tutores": self.cadastro.total_tutores(),
            "animais": self.cadastro.total_animais(),

            "espera_normal":
                self.atendimento.total_espera_normal(),

            "emergencias":
                self.atendimento.total_emergencias(),

            "total_espera":
                self.atendimento.total_espera(),

            "consultorios_livres":
                self.atendimento.total_consultorios_livres(),

            "consultorios_ocupados":
                self.total_consultorios_ocupados(),

            "prontuarios_abertos":
                self.prontuarios.total_abertos(),

            "aguardando_pagamento":
                self.prontuarios.total_aguardando_pagamento(),

            "atendimentos_finalizados":
                self.prontuarios.total_fechados(),

            "produtos":
                self.estoque.total_produtos(),

            "unidades_estoque":
                self.estoque.total_unidades(),

            "alertas_estoque":
                self.estoque.total_alertas(),

            "valor_estoque":
                self.estoque.valor_total_estoque(),

            "valor_perdas":
                self.estoque.valor_total_perdas(),

            "receita":
                self.financeiro.receita_total()
        }
