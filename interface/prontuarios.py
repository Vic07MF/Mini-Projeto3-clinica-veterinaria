import customtkinter as ctk

from decimal import Decimal, InvalidOperation

from interface.tema import Tema

from interface.componentes import (
    Pagina, Cartao, Botao, Tabela,
    Formulario, moeda, data_hora,
    confirmar, mensagem_erro
)


class TelaProntuarios(Pagina):

    def __init__(self, master, app):
        super().__init__(
            master, app,
            "Prontuários",
            "Gerencie medicamentos, procedimentos e alta."
        )

        self.prontuario = None

        cartao = Cartao(
            self.conteudo, "Selecionar prontuário"
        )
        cartao.pack(fill="x")

        opcoes = [
            f"{p.numero:04d} | {p.animal.nome}"
            for p in self.clinica.prontuarios.listar_prontuarios()
        ]

        self.seletor = ctk.CTkComboBox(
            cartao.corpo,
            values=opcoes,
            state="readonly",
            command=self.carregar
        )
        self.seletor.pack(fill="x")

        escolhido = next(
            (
                opcao for opcao in opcoes
                if int(opcao.split(" | ")[0])
                == app.prontuario_selecionado
            ),
            opcoes[0] if opcoes else ""
        )

        self.seletor.set(escolhido)

        self.area = ctk.CTkFrame(
            self.conteudo, fg_color="transparent"
        )
        self.area.pack(fill="both", expand=True)

        self.carregar()

    def carregar(self, valor=None):
        for widget in self.area.winfo_children():
            widget.destroy()

        if not self.seletor.get():
            ctk.CTkLabel(
                self.area,
                text="Nenhum prontuário cadastrado."
            ).pack(pady=25)
            return

        numero = int(
            self.seletor.get().split(" | ")[0]
        )

        self.prontuario = (
            self.clinica.prontuarios.obter_prontuario(numero)
        )

        self.app.prontuario_selecionado = numero

        p = self.prontuario

        cartao = Cartao(
            self.area,
            f"Prontuário #{p.numero:04d}"
        )
        cartao.pack(fill="x", pady=10)

        for texto in (
            f"Paciente: {p.animal.nome}",
            f"Tutor: {p.tutor.nome}",
            f"Veterinário: {p.veterinario}",
            f"Abertura: {data_hora(p.data_abertura)}",
            f"Estado: {p.estado.value}",
            f"Data da alta: "
            f"{data_hora(p.data_alta) if p.data_alta else '-'}",
            f"Fechamento: "
            f"{data_hora(p.data_fechamento) if p.data_fechamento else '-'}",
            f"Observações da alta: {p.observacoes_alta or '-'}"
        ):
            ctk.CTkLabel(
                cartao.corpo,
                text=texto,
                text_color=Tema.TEXTO
            ).pack(anchor="w")

        self.criar_medicamentos()
        self.criar_procedimentos()

        resumo = Cartao(self.area, "Resumo financeiro")
        resumo.pack(fill="x", pady=10)

        for texto in (
            f"Medicamentos: {moeda(p.valor_medicamentos())}",
            f"Procedimentos: {moeda(p.valor_procedimentos())}"
        ):
            ctk.CTkLabel(
                resumo.corpo,
                text=texto,
                text_color=Tema.TEXTO
            ).pack(anchor="w", pady=3)

        ctk.CTkLabel(
            resumo.corpo,
            text=f"Total: {moeda(p.valor_total())}",
            font=(Tema.FONTE, 22, "bold"),
            text_color=Tema.PRIMARIA
        ).pack(anchor="w", pady=10)

        if not p.esta_fechado():
            ctk.CTkLabel(
                resumo.corpo,
                text="Valores estimados até o fechamento.",
                text_color=Tema.TEXTO_SECUNDARIO
            ).pack(anchor="w")

        acoes = Cartao(self.area, "Ações do prontuário")
        acoes.pack(fill="x", pady=10)

        if p.esta_aberto():
            Botao(
                acoes.corpo,
                "Editar diagnóstico",
                lambda: self.app.abrir_prontuario(
                    p.numero, "diagnostico"
                ),
                variante="secundario"
            ).pack(fill="x", pady=4)

            Botao(
                acoes.corpo,
                "Conceder alta veterinária",
                self.conceder_alta
            ).pack(fill="x", pady=4)

        elif not p.esta_fechado():
            Botao(
                acoes.corpo,
                "Continuar para pagamento",
                lambda: self.app.abrir_prontuario(
                    p.numero, "financeiro"
                )
            ).pack(fill="x")

        else:
            ctk.CTkLabel(
                acoes.corpo,
                text="Atendimento finalizado",
                font=(Tema.FONTE, 18, "bold"),
                text_color=Tema.PRIMARIA
            ).pack(anchor="w", pady=5)

            if p.pagamento is not None:
                for texto in (
                    f"Pagamento: {p.pagamento.forma.value}",
                    f"Pagador: {p.pagamento.pagador}",
                    f"Parcelas: {p.pagamento.parcelas}",
                    f"Valor pago: {moeda(p.pagamento.valor_total)}"
                ):
                    ctk.CTkLabel(
                        acoes.corpo,
                        text=texto,
                        text_color=Tema.TEXTO
                    ).pack(anchor="w", pady=3)

        Botao(
            acoes.corpo,
            "Consultar diagnóstico",
            lambda: self.consultar_diagnostico(),
            variante="secundario"
        ).pack(fill="x", pady=8)

    def criar_medicamentos(self):
        cartao = Cartao(self.area, "Medicamentos")
        cartao.pack(fill="x", pady=10)

        if self.prontuario.esta_aberto():
            barra = ctk.CTkFrame(
                cartao.corpo, fg_color="transparent"
            )
            barra.pack(fill="x", pady=5)

            Botao(
                barra, "+ Medicamento",
                self.adicionar_medicamento
            ).pack(side="left", padx=3)

            Botao(
                barra, "Remover",
                self.remover_medicamento,
                variante="perigo"
            ).pack(side="left", padx=3)

        self.tabela_medicamentos = Tabela(
            cartao.corpo,
            (
                ("codigo", "Código", 100),
                ("nome", "Medicamento", 230),
                ("quantidade", "Quantidade", 100),
                ("valor", "Valor total", 120)
            ),
            altura=5
        )
        self.tabela_medicamentos.pack(fill="x")

        for medicamento in self.prontuario.medicamentos:
            self.tabela_medicamentos.inserir((
                medicamento.codigo,
                medicamento.nome,
                medicamento.quantidade,
                moeda(medicamento.valor_total)
            ))

    def adicionar_medicamento(self):
        produtos = [
            f"{p.codigo} | {p.nome}"
            for p in self.clinica.estoque.listar_produtos()
        ]

        if not produtos:
            mensagem_erro("Cadastre produtos no estoque.")
            return

        janela = Formulario(
            self, "Adicionar medicamento",
            altura=350
        )

        produto = janela.adicionar_selecao(
            "Produto", produtos
        )

        quantidade = janela.adicionar_campo(
            "Quantidade", valor="1"
        )

        def salvar():
            try:
                self.clinica.adicionar_medicamento(
                    self.prontuario.numero,
                    produto.get().split(" | ")[0],
                    int(quantidade.get())
                )
                janela.destroy()
                self.carregar()

            except ValueError as erro:
                mensagem_erro(str(erro))

        janela.adicionar_botao("Adicionar", salvar)

    def remover_medicamento(self):
        item = self.tabela_medicamentos.selecionado()

        if item is None:
            mensagem_erro("Selecione um medicamento.")
            return

        if not confirmar("Remover medicamento?"):
            return

        try:
            self.clinica.remover_medicamento(
                self.prontuario.numero,
                item[0]
            )
            self.carregar()

        except ValueError as erro:
            mensagem_erro(str(erro))

    def criar_procedimentos(self):
        cartao = Cartao(self.area, "Procedimentos")
        cartao.pack(fill="x", pady=10)

        if self.prontuario.esta_aberto():
            barra = ctk.CTkFrame(
                cartao.corpo, fg_color="transparent"
            )
            barra.pack(fill="x", pady=5)

            Botao(
                barra, "+ Procedimento",
                self.adicionar_procedimento
            ).pack(side="left", padx=3)

            Botao(
                barra, "Remover",
                self.remover_procedimento,
                variante="perigo"
            ).pack(side="left", padx=3)

        self.tabela_procedimentos = Tabela(
            cartao.corpo,
            (
                ("numero", "Nº", 70),
                ("nome", "Procedimento", 260),
                ("valor", "Valor", 120)
            ),
            altura=5
        )
        self.tabela_procedimentos.pack(fill="x")

        for procedimento in self.prontuario.procedimentos:
            self.tabela_procedimentos.inserir((
                procedimento.numero,
                procedimento.nome,
                moeda(procedimento.valor)
            ))

    def adicionar_procedimento(self):
        janela = Formulario(
            self, "Adicionar procedimento",
            altura=350
        )

        nome = janela.adicionar_campo("Procedimento")
        valor = janela.adicionar_campo("Valor (R$)")

        def salvar():
            try:
                self.clinica.adicionar_procedimento(
                    self.prontuario.numero,
                    nome.get(),
                    Decimal(valor.get().replace(",", "."))
                )

                janela.destroy()
                self.carregar()

            except (ValueError, InvalidOperation) as erro:
                mensagem_erro(str(erro))

        janela.adicionar_botao("Adicionar", salvar)

    def remover_procedimento(self):
        item = self.tabela_procedimentos.selecionado()

        if item is None:
            mensagem_erro("Selecione um procedimento.")
            return

        if not confirmar("Remover procedimento?"):
            return

        try:
            self.clinica.remover_procedimento(
                self.prontuario.numero,
                int(item[0])
            )
            self.carregar()

        except ValueError as erro:
            mensagem_erro(str(erro))

    def conceder_alta(self):
        janela = Formulario(
            self, "Alta veterinária",
            altura=400
        )

        observacoes = ctk.CTkTextbox(
            janela.corpo, height=150
        )
        observacoes.pack(fill="x")

        def salvar():
            try:
                self.clinica.conceder_alta(
                    self.prontuario.numero,
                    observacoes.get("1.0", "end").strip()
                )

                janela.destroy()

                self.app.abrir_prontuario(
                    self.prontuario.numero,
                    "financeiro"
                )

            except ValueError as erro:
                mensagem_erro(str(erro))

        janela.adicionar_botao("Confirmar alta", salvar)

    def consultar_diagnostico(self):
        p = self.prontuario
        diagnostico = p.diagnostico

        janela = Formulario(
            self,
            f"Diagnóstico — {p.animal.nome}",
            altura=700
        )

        texto = ctk.CTkTextbox(
            janela.corpo,
            height=480,
            wrap="word"
        )
        texto.pack(fill="both", expand=True, pady=10)

        texto.insert("end", "EXAME FÍSICO\n\n")

        for no, nivel in diagnostico.percorrer():
            estrutura = no.dado

            texto.insert(
                "end",
                f"{'    ' * nivel}"
                f"{estrutura.nome} — "
                f"{estrutura.estado.value}\n"
            )

            if estrutura.observacao:
                texto.insert(
                    "end",
                    f"{'    ' * (nivel + 1)}"
                    f"Observação: {estrutura.observacao}\n"
                )

        parametros = diagnostico.parametros

        texto.insert("end", "\nPARÂMETROS CLÍNICOS\n\n")

        for nome, valor in (
            ("Peso", parametros.peso),
            ("Temperatura", parametros.temperatura),
            ("Frequência cardíaca", parametros.frequencia_cardiaca),
            ("Frequência respiratória", parametros.frequencia_respiratoria),
            ("Preenchimento capilar", parametros.preenchimento_capilar)
        ):
            texto.insert(
                "end",
                f"{nome}: {valor if valor is not None else '-'}\n"
            )

        texto.insert(
            "end",
            f"\nOBSERVAÇÕES CLÍNICAS\n\n"
            f"{diagnostico.observacoes or '-'}\n"
        )

        texto.insert("end", "\nEXAMES COMPLEMENTARES\n\n")

        for exame in diagnostico.listar_exames():
            texto.insert(
                "end",
                f"{exame.nome}\n"
                f"Tipo: {exame.tipo.value}\n"
                f"Estado: {exame.estado.value}\n"
                f"Justificativa: {exame.justificativa or '-'}\n"
                f"Resultado: {exame.resultado or '-'}\n\n"
            )

        texto.configure(state="disabled")

        janela.adicionar_botao(
            "Fechar consulta", janela.destroy
        )

    def atualizar(self):
        self.carregar()