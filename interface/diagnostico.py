import customtkinter as ctk

from tkinter import ttk

from modelos.diagnostico import EstadoSaude
from modelos.exame import TipoExame

from interface.tema import Tema

from interface.componentes import (
    Pagina,
    Cartao,
    Botao,
    Indicador,
    Tabela,
    Formulario,
    Campo,
    mensagem_erro,
    mensagem_sucesso,
    confirmar
)


class TelaDiagnostico(Pagina):

    def __init__(self, master, app):
        super().__init__(
            master,
            app,
            "Diagnóstico clínico",
            "Registre a avaliação física e exames complementares."
        )

        self.prontuario = None
        self.diagnostico = None

        self.criar_seletor()

        self.area = ctk.CTkFrame(
            self.conteudo,
            fg_color="transparent"
        )

        self.area.pack(fill="both", expand=True)

        self.carregar_selecionado()

    def criar_seletor(self):
        cartao = Cartao(
            self.conteudo,
            "Paciente em atendimento"
        )

        cartao.pack(fill="x", pady=5)

        opcoes = [
            f"{p.numero:04d} | {p.animal.nome}"
            for p in self.clinica.prontuarios.listar_abertos()
        ]

        self.seletor = ctk.CTkComboBox(
            cartao.corpo,
            values=opcoes,
            state="readonly",
            command=self.carregar_selecionado
        )

        self.seletor.pack(fill="x")

        escolhido = ""

        for opcao in opcoes:
            numero = int(opcao.split(" | ")[0])

            if numero == self.app.prontuario_selecionado:
                escolhido = opcao
                break

        if not escolhido and opcoes:
            escolhido = opcoes[0]

        self.seletor.set(escolhido)

    def carregar_selecionado(self, valor=None):
        for widget in self.area.winfo_children():
            widget.destroy()

        selecionado = self.seletor.get()

        if not selecionado:
            ctk.CTkLabel(
                self.area,
                text="Não há prontuários abertos."
            ).pack(pady=30)

            return

        numero = int(selecionado.split(" | ")[0])

        try:
            self.prontuario = (
                self.clinica.prontuarios.obter_prontuario(
                    numero
                )
            )

            self.diagnostico = (
                self.clinica.obter_diagnostico(numero)
            )

            self.app.prontuario_selecionado = numero

            self.criar_resumo()
            self.criar_arvore()
            self.criar_parametros()
            self.criar_exames()
            self.criar_observacoes()

            self.atualizar()

        except ValueError as erro:
            mensagem_erro(str(erro))

    def criar_resumo(self):
        grade = ctk.CTkFrame(
            self.area,
            fg_color="transparent"
        )

        grade.pack(fill="x", pady=10)

        self.saudaveis = Indicador(
            grade,
            "Saudáveis",
            cor=Tema.SUCESSO
        )

        self.alterados = Indicador(
            grade,
            "Alterados",
            cor=Tema.ERRO
        )

        self.nao_avaliados = Indicador(
            grade,
            "Não avaliados"
        )

        for i, indicador in enumerate(
            (
                self.saudaveis,
                self.alterados,
                self.nao_avaliados
            )
        ):
            grade.grid_columnconfigure(i, weight=1)

            indicador.grid(
                row=0,
                column=i,
                sticky="nsew",
                padx=5
            )

    def criar_arvore(self):
        cartao = Cartao(
            self.area,
            "Exame físico — árvore N-ária"
        )

        cartao.pack(fill="x", pady=5)

        self.arvore = ttk.Treeview(
            cartao.corpo,
            columns=("codigo", "estado", "observacao"),
            show="tree headings",
            height=15,
            selectmode="browse"
        )

        self.arvore.heading(
            "#0",
            text="Estrutura anatômica"
        )

        self.arvore.heading("codigo", text="Código")
        self.arvore.heading("estado", text="Estado")
        self.arvore.heading("observacao", text="Observação")

        self.arvore.column("#0", width=270)
        self.arvore.column("codigo", width=70)
        self.arvore.column("estado", width=110)
        self.arvore.column("observacao", width=220)

        self.arvore.tag_configure(
            "saudavel",
            foreground=Tema.SUCESSO
        )

        self.arvore.tag_configure(
            "alterado",
            foreground=Tema.ERRO
        )

        self.arvore.tag_configure(
            "nao_avaliado",
            foreground=Tema.TEXTO_SECUNDARIO
        )

        self.arvore.pack(fill="both", expand=True)

        self.arvore.bind(
            "<Double-1>",
            lambda evento: self.avaliar_estrutura()
        )

        Botao(
            cartao.corpo,
            "Avaliar estrutura selecionada",
            self.avaliar_estrutura
        ).pack(anchor="w", pady=(12, 0))

    def preencher_arvore(self):
        for item in self.arvore.get_children():
            self.arvore.delete(item)

        pais = {}

        for no, nivel in self.diagnostico.percorrer():
            dado = no.dado

            pai = (
                ""
                if nivel == 0
                else pais[nivel - 1]
            )

            tags = {
                EstadoSaude.SAUDAVEL: "saudavel",
                EstadoSaude.ALTERADO: "alterado",
                EstadoSaude.NAO_AVALIADO: "nao_avaliado"
            }

            item = self.arvore.insert(
                pai,
                "end",
                text=dado.nome,
                values=(
                    dado.codigo or "",
                    dado.estado.value,
                    dado.observacao
                ),
                tags=(tags[dado.estado],),
                open=nivel < 1
            )

            pais[nivel] = item

    def avaliar_estrutura(self):
        selecao = self.arvore.selection()

        if not selecao:
            mensagem_erro("Selecione uma estrutura.")
            return

        item = self.arvore.item(selecao[0])

        nome = item["text"]
        codigo = item["values"][0]

        identificador = str(codigo or nome)

        no = self.diagnostico.buscar_estrutura(
            identificador
        )

        if no is None:
            mensagem_erro("Estrutura não encontrada.")
            return

        janela = Formulario(
            self,
            f"Avaliar: {nome}",
            altura=400
        )

        estado = janela.adicionar_selecao(
            "Estado de saúde",
            [e.value for e in EstadoSaude]
        )

        estado.set(no.dado.estado.value)

        observacao = janela.adicionar_campo(
            "Observação",
            valor=no.dado.observacao
        )

        def salvar():
            try:
                self.clinica.avaliar_estrutura(
                    self.prontuario.numero,
                    identificador,
                    EstadoSaude(estado.get()),
                    observacao.get()
                )

                janela.destroy()
                self.atualizar()

            except ValueError as erro:
                mensagem_erro(str(erro))

        janela.adicionar_botao(
            "Salvar avaliação",
            salvar
        )

    def criar_parametros(self):
        cartao = Cartao(
            self.area,
            "Parâmetros clínicos"
        )

        cartao.pack(fill="x", pady=10)

        grade = ctk.CTkFrame(
            cartao.corpo,
            fg_color="transparent"
        )

        grade.pack(fill="x")

        parametros = self.diagnostico.parametros

        dados = (
            ("peso", "Peso (kg)"),
            ("temperatura", "Temperatura (°C)"),
            ("frequencia_cardiaca", "Frequência cardíaca"),
            ("frequencia_respiratoria", "Frequência respiratória"),
            ("preenchimento_capilar", "Preenchimento capilar (s)")
        )

        self.campos_parametros = {}

        for i, (chave, titulo) in enumerate(dados):
            valor = getattr(parametros, chave)

            campo = Campo(
                grade,
                titulo,
                valor=valor if valor is not None else ""
            )

            grade.grid_columnconfigure(
                i % 2,
                weight=1
            )

            campo.grid(
                row=i // 2,
                column=i % 2,
                sticky="ew",
                padx=5
            )

            self.campos_parametros[chave] = campo

        Botao(
            cartao.corpo,
            "Salvar parâmetros",
            self.salvar_parametros
        ).pack(anchor="w", pady=8)

    def salvar_parametros(self):
        try:
            diagnostico = self.clinica.obter_diagnostico(
                self.prontuario.numero
            )

            valores = {}

            for chave, campo in self.campos_parametros.items():
                texto = campo.get().replace(",", ".")

                valores[chave] = (
                    float(texto)
                    if texto
                    else None
                )

            diagnostico.registrar_parametros(
                **valores
            )

            mensagem_sucesso(
                "Parâmetros clínicos registrados."
            )

        except ValueError as erro:
            mensagem_erro(str(erro))

    def criar_exames(self):
        cartao = Cartao(
            self.area,
            "Exames complementares"
        )

        cartao.pack(fill="x", pady=10)

        barra = ctk.CTkFrame(
            cartao.corpo,
            fg_color="transparent"
        )

        barra.pack(fill="x", pady=(0, 12))

        Botao(
            barra,
            "+ Solicitar exame",
            self.solicitar_exame
        ).pack(side="left", padx=3)

        Botao(
            barra,
            "Registrar resultado",
            self.registrar_resultado,
            variante="secundario"
        ).pack(side="left", padx=3)

        Botao(
            barra,
            "Cancelar",
            self.cancelar_exame,
            variante="perigo"
        ).pack(side="left", padx=3)

        self.tabela_exames = Tabela(
            cartao.corpo,
            (
                ("numero", "Nº", 50),
                ("nome", "Exame", 160),
                ("tipo", "Tipo", 110),
                ("estado", "Estado", 100),
                ("resultado", "Resultado", 200)
            ),
            altura=5
        )

        self.tabela_exames.pack(fill="x")

    def solicitar_exame(self):
        janela = Formulario(
            self,
            "Solicitar exame",
            altura=420
        )

        nome = janela.adicionar_campo("Nome do exame")

        tipo = janela.adicionar_selecao(
            "Tipo",
            [t.value for t in TipoExame]
        )

        justificativa = janela.adicionar_campo(
            "Justificativa"
        )

        def salvar():
            try:
                diagnostico = self.clinica.obter_diagnostico(
                    self.prontuario.numero
                )

                diagnostico.solicitar_exame(
                    nome.get(),
                    TipoExame(tipo.get()),
                    justificativa.get()
                )

                janela.destroy()
                self.atualizar()

            except ValueError as erro:
                mensagem_erro(str(erro))

        janela.adicionar_botao(
            "Solicitar exame",
            salvar
        )

    def registrar_resultado(self):
        selecionado = self.tabela_exames.selecionado()

        if selecionado is None:
            mensagem_erro("Selecione um exame.")
            return

        numero = int(selecionado[0])

        janela = Formulario(
            self,
            "Resultado do exame",
            altura=350
        )

        resultado = ctk.CTkTextbox(
            janela.corpo,
            height=150
        )

        resultado.pack(fill="x")

        def salvar():
            try:
                diagnostico = self.clinica.obter_diagnostico(
                    self.prontuario.numero
                )

                diagnostico.registrar_resultado_exame(
                    numero,
                    resultado.get("1.0", "end").strip()
                )

                janela.destroy()
                self.atualizar()

            except ValueError as erro:
                mensagem_erro(str(erro))

        janela.adicionar_botao(
            "Salvar resultado",
            salvar
        )

    def cancelar_exame(self):
        selecionado = self.tabela_exames.selecionado()

        if selecionado is None:
            mensagem_erro("Selecione um exame.")
            return

        if not confirmar("Cancelar o exame selecionado?"):
            return

        try:
            diagnostico = self.clinica.obter_diagnostico(
                self.prontuario.numero
            )

            diagnostico.cancelar_exame(
                int(selecionado[0])
            )

            self.atualizar()

        except ValueError as erro:
            mensagem_erro(str(erro))

    def criar_observacoes(self):
        cartao = Cartao(
            self.area,
            "Observações gerais"
        )

        cartao.pack(fill="x", pady=10)

        self.observacoes = ctk.CTkTextbox(
            cartao.corpo,
            height=120,
            border_width=1,
            border_color=Tema.BORDA
        )

        self.observacoes.pack(fill="x")

        self.observacoes.insert(
            "1.0",
            self.diagnostico.observacoes
        )

        Botao(
            cartao.corpo,
            "Salvar observações",
            self.salvar_observacoes
        ).pack(anchor="w", pady=10)

        Botao(
            cartao.corpo,
            "Continuar para prontuário",
            self.continuar
        ).pack(fill="x")

    def salvar_observacoes(self):
        try:
            diagnostico = self.clinica.obter_diagnostico(
                self.prontuario.numero
            )

            diagnostico.registrar_observacoes(
                self.observacoes.get("1.0", "end")
            )

            mensagem_sucesso(
                "Observações registradas."
            )

        except ValueError as erro:
            mensagem_erro(str(erro))

    def continuar(self):
        try:
            diagnostico = self.clinica.obter_diagnostico(
                self.prontuario.numero
            )

            diagnostico.registrar_observacoes(
                self.observacoes.get("1.0", "end")
            )

            self.app.abrir_prontuario(
                self.prontuario.numero,
                "prontuarios"
            )

        except ValueError as erro:
            mensagem_erro(str(erro))

    def atualizar(self):
        if self.diagnostico is None:
            return

        saudaveis, alterados, nao_avaliados = (
            self.diagnostico.resumo_avaliacao()
        )

        self.saudaveis.definir_valor(saudaveis)
        self.alterados.definir_valor(alterados)
        self.nao_avaliados.definir_valor(nao_avaliados)

        self.preencher_arvore()

        self.tabela_exames.limpar()

        for exame in self.diagnostico.listar_exames():
            self.tabela_exames.inserir(
                (
                    exame.numero,
                    exame.nome,
                    exame.tipo.value,
                    exame.estado.value,
                    exame.resultado or "-"
                )
            )