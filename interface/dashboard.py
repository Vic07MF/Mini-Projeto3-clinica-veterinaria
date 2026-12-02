import customtkinter as ctk

from interface.tema import Tema

from interface.componentes import (
    Pagina,
    Cartao,
    Indicador,
    Tabela,
    Botao,
    Formulario,
    moeda,
    data_hora,
    mensagem_erro
)


class Dashboard(Pagina):

    def __init__(self, master, app):
        super().__init__(
            master,
            app,
            "Visão geral",
            "Acompanhe os principais indicadores da clínica."
        )

        self.indicadores = {}

        self.criar_indicadores()
        self.criar_proximo_atendimento()
        self.criar_fila()
        self.criar_financeiro()

        self.atualizar()

    def criar_indicadores(self):
        grade = ctk.CTkFrame(
            self.conteudo,
            fg_color="transparent"
        )

        grade.pack(fill="x")

        for coluna in range(3):
            grade.grid_columnconfigure(
                coluna,
                weight=1,
                uniform="indicadores"
            )

        dados = (
            ("tutores", "Tutores cadastrados"),
            ("animais", "Pacientes cadastrados"),
            ("total_espera", "Fila de espera"),
            ("emergencias", "Emergências"),
            ("consultorios_livres", "Consultórios livres"),
            ("alertas_estoque", "Alertas de estoque"),
            ("prontuarios_abertos", "Prontuários abertos"),
            ("aguardando_pagamento", "Aguardando pagamento"),
            ("atendimentos_finalizados", "Finalizados")
        )

        for i, (chave, titulo) in enumerate(dados):
            cor = Tema.PRIMARIA

            if chave == "emergencias":
                cor = Tema.ERRO

            elif chave == "alertas_estoque":
                cor = Tema.ALERTA

            indicador = Indicador(
                grade,
                titulo,
                cor=cor
            )

            indicador.grid(
                row=i // 3,
                column=i % 3,
                sticky="nsew",
                padx=5,
                pady=5
            )

            self.indicadores[chave] = indicador

    def criar_proximo_atendimento(self):
        cartao = Cartao(
            self.conteudo,
            "Próximo atendimento"
        )

        cartao.pack(fill="x", pady=10)

        self.proximo_nome = ctk.CTkLabel(
            cartao.corpo,
            text="",
            font=(Tema.FONTE, 22, "bold"),
            text_color=Tema.PRIMARIA
        )

        self.proximo_nome.pack(anchor="w")

        self.proximo_detalhes = ctk.CTkLabel(
            cartao.corpo,
            text="",
            font=(Tema.FONTE, 13),
            text_color=Tema.TEXTO_SECUNDARIO,
            justify="left"
        )

        self.proximo_detalhes.pack(
            anchor="w",
            pady=(5, 12)
        )

        self.botao_iniciar = Botao(
            cartao.corpo,
            "Iniciar atendimento",
            self.iniciar_atendimento
        )

        self.botao_iniciar.pack(anchor="w")

    def criar_fila(self):
        cartao = Cartao(
            self.conteudo,
            "Fila de espera"
        )

        cartao.pack(fill="x", pady=10)

        self.tabela_fila = Tabela(
            cartao.corpo,
            (
                ("posicao", "Posição", 70),
                ("animal", "Paciente", 120),
                ("tutor", "Tutor", 160),
                ("prioridade", "Prioridade", 110),
                ("chegada", "Chegada", 150)
            ),
            altura=5
        )

        self.tabela_fila.pack(fill="both")

    def criar_financeiro(self):
        grade = ctk.CTkFrame(
            self.conteudo,
            fg_color="transparent"
        )

        grade.pack(fill="x", pady=5)

        for coluna in range(3):
            grade.grid_columnconfigure(
                coluna,
                weight=1,
                uniform="financeiro"
            )

        dados = (
            ("receita", "Receita total"),
            ("valor_estoque", "Valor do estoque"),
            ("valor_perdas", "Perdas de estoque")
        )

        for i, (chave, titulo) in enumerate(dados):
            indicador = Indicador(
                grade,
                titulo,
                "R$ 0,00"
            )

            indicador.grid(
                row=0,
                column=i,
                sticky="nsew",
                padx=5,
                pady=5
            )

            self.indicadores[chave] = indicador

    def iniciar_atendimento(self):
        janela = Formulario(
            self,
            "Iniciar atendimento",
            altura=300
        )

        veterinario = janela.adicionar_campo(
            "Veterinário responsável",
            "Nome do profissional"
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
            "Confirmar atendimento",
            salvar
        )

    def atualizar(self):
        dados = self.clinica.indicadores()

        monetarios = (
            "receita",
            "valor_estoque",
            "valor_perdas"
        )

        for chave, indicador in self.indicadores.items():
            valor = dados[chave]

            if chave in monetarios:
                valor = moeda(valor)

            indicador.definir_valor(valor)

        proximo = self.clinica.indicar_proximo()

        if proximo is None:
            self.proximo_nome.configure(
                text="Nenhum paciente disponível"
            )

            self.proximo_detalhes.configure(
                text=(
                    "A fila está vazia ou todos "
                    "os consultórios estão ocupados."
                )
            )

            self.botao_iniciar.configure(
                state="disabled"
            )

        else:
            self.proximo_nome.configure(
                text=proximo.animal.nome
            )

            self.proximo_detalhes.configure(
                text=(
                    f"Tutor: {proximo.tutor.nome}\n"
                    f"Prioridade: {proximo.prioridade}\n"
                    f"Queixa: {proximo.queixa}"
                )
            )

            self.botao_iniciar.configure(
                state="normal"
            )

        self.tabela_fila.limpar()

        posicao = 1

        filas = (
            self.clinica.atendimento.listar_fila_emergencia(),
            self.clinica.atendimento.listar_fila_normal()
        )

        for fila in filas:
            for atendimento in fila:
                self.tabela_fila.inserir(
                    (
                        posicao,
                        atendimento.animal.nome,
                        atendimento.tutor.nome,
                        atendimento.prioridade,
                        data_hora(
                            atendimento.data_chegada
                        )
                    )
                )

                posicao += 1