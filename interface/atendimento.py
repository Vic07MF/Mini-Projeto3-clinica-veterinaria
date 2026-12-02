import customtkinter as ctk

from interface.tema import Tema

from interface.componentes import (
    Pagina,
    Cartao,
    Indicador,
    Botao,
    Tabela,
    Formulario,
    data_hora,
    mensagem_erro,
    mensagem_sucesso
)


class TelaAtendimento(Pagina):

    def __init__(self, master, app):
        super().__init__(
            master,
            app,
            "Atendimentos",
            "Controle as chegadas e as filas prioritárias."
        )

        self.criar_resumo()
        self.criar_acoes()
        self.criar_filas()

        self.atualizar()

    def criar_resumo(self):
        grade = ctk.CTkFrame(
            self.conteudo,
            fg_color="transparent"
        )

        grade.pack(fill="x")

        for i in range(3):
            grade.grid_columnconfigure(i, weight=1)

        self.ind_normal = Indicador(
            grade,
            "Fila normal"
        )

        self.ind_emergencia = Indicador(
            grade,
            "Emergências",
            cor=Tema.ERRO
        )

        self.ind_livres = Indicador(
            grade,
            "Consultórios livres"
        )

        for i, indicador in enumerate(
            (
                self.ind_normal,
                self.ind_emergencia,
                self.ind_livres
            )
        ):
            indicador.grid(
                row=0,
                column=i,
                sticky="nsew",
                padx=5
            )

    def criar_acoes(self):
        cartao = Cartao(
            self.conteudo,
            "Controle de atendimento"
        )

        cartao.pack(fill="x", pady=15)

        self.proximo = ctk.CTkLabel(
            cartao.corpo,
            text="",
            font=(Tema.FONTE, 18, "bold"),
            text_color=Tema.PRIMARIA
        )

        self.proximo.pack(anchor="w")

        barra = ctk.CTkFrame(
            cartao.corpo,
            fg_color="transparent"
        )

        barra.pack(fill="x", pady=(12, 0))

        Botao(
            barra,
            "+ Registrar chegada",
            self.registrar_chegada
        ).pack(side="left", padx=3)

        self.botao_chamar = Botao(
            barra,
            "Chamar próximo",
            self.chamar_proximo
        )

        self.botao_chamar.pack(
            side="left",
            padx=3
        )

    def criar_filas(self):
        colunas = (
            ("posicao", "Posição", 65),
            ("animal", "Paciente", 120),
            ("tutor", "Tutor", 150),
            ("queixa", "Queixa", 220),
            ("chegada", "Chegada", 150)
        )

        emergencia = Cartao(
            self.conteudo,
            "Fila de emergência"
        )

        emergencia.pack(fill="x", pady=5)

        self.tabela_emergencia = Tabela(
            emergencia.corpo,
            colunas,
            altura=5
        )

        self.tabela_emergencia.pack(fill="x")

        normal = Cartao(
            self.conteudo,
            "Fila normal"
        )

        normal.pack(fill="x", pady=15)

        self.tabela_normal = Tabela(
            normal.corpo,
            colunas,
            altura=7
        )

        self.tabela_normal.pack(fill="x")

    def registrar_chegada(self):
        tutores = list(
            self.clinica.cadastro.listar_tutores()
        )

        if not tutores:
            mensagem_erro(
                "Cadastre um tutor e um animal primeiro."
            )
            return

        janela = Formulario(
            self,
            "Registrar chegada",
            altura=530
        )

        opcoes = [
            f"{t.nome} | {t.cpf}"
            for t in tutores
        ]

        tutor = janela.adicionar_selecao(
            "Tutor",
            opcoes
        )

        animal = janela.adicionar_selecao(
            "Animal",
            []
        )

        queixa = janela.adicionar_campo(
            "Queixa principal"
        )

        emergencia = ctk.BooleanVar(value=False)

        ctk.CTkCheckBox(
            janela.corpo,
            text="Atendimento de emergência",
            variable=emergencia,
            fg_color=Tema.ERRO,
            hover_color="#963939"
        ).pack(anchor="w", pady=12)

        def atualizar_animais(valor=None):
            cpf = tutor.get().split(" | ")[-1]

            animais = [
                a.nome
                for a in self.clinica.cadastro.listar_animais(
                    cpf
                )
            ]

            animal.configure(values=animais)

            animal.set(
                animais[0] if animais else ""
            )

        tutor.configure(command=atualizar_animais)

        atualizar_animais()

        def salvar():
            try:
                cpf = tutor.get().split(" | ")[-1]

                self.clinica.registrar_chegada(
                    cpf,
                    animal.get(),
                    queixa.get(),
                    emergencia.get()
                )

                janela.destroy()
                self.atualizar()

                mensagem_sucesso(
                    "Chegada registrada com sucesso."
                )

            except ValueError as erro:
                mensagem_erro(str(erro))

        janela.adicionar_botao(
            "Registrar chegada",
            salvar
        )

    def chamar_proximo(self):
        janela = Formulario(
            self,
            "Chamar próximo paciente",
            altura=300
        )

        veterinario = janela.adicionar_campo(
            "Veterinário responsável"
        )

        def salvar():
            try:
                consultorio, prontuario = (
                    self.clinica.iniciar_atendimento(
                        veterinario.get()
                    )
                )

                janela.destroy()

                self.app.abrir_prontuario(
                    prontuario.numero,
                    "diagnostico"
                )

            except ValueError as erro:
                mensagem_erro(str(erro))

        janela.adicionar_botao(
            "Iniciar atendimento",
            salvar
        )

    def preencher_fila(self, tabela, fila):
        tabela.limpar()

        for i, atendimento in enumerate(fila, 1):
            tabela.inserir(
                (
                    i,
                    atendimento.animal.nome,
                    atendimento.tutor.nome,
                    atendimento.queixa,
                    data_hora(atendimento.data_chegada)
                )
            )

    def atualizar(self):
        servico = self.clinica.atendimento

        self.ind_normal.definir_valor(
            servico.total_espera_normal()
        )

        self.ind_emergencia.definir_valor(
            servico.total_emergencias()
        )

        self.ind_livres.definir_valor(
            servico.total_consultorios_livres()
        )

        self.preencher_fila(
            self.tabela_emergencia,
            servico.listar_fila_emergencia()
        )

        self.preencher_fila(
            self.tabela_normal,
            servico.listar_fila_normal()
        )

        proximo = self.clinica.indicar_proximo()

        if proximo is None:
            self.proximo.configure(
                text="Nenhum paciente disponível."
            )

            self.botao_chamar.configure(
                state="disabled"
            )

        else:
            self.proximo.configure(
                text=(
                    f"Próximo: {proximo.animal.nome}"
                    f" — {proximo.prioridade}"
                )
            )

            self.botao_chamar.configure(
                state="normal"
            )