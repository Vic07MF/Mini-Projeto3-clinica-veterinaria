import customtkinter as ctk

from modelos.pagamento import FormaPagamento

from interface.tema import Tema

from interface.componentes import (
    Pagina, Cartao, Botao, Campo,
    Indicador, Tabela, moeda,
    confirmar, mensagem_erro,
    mensagem_sucesso
)


class TelaFinanceiro(Pagina):

    def __init__(self, master, app):
        super().__init__(
            master, app,
            "Financeiro",
            "Realize pagamentos e finalize atendimentos."
        )

        self.prontuario = None

        dados = self.clinica.indicadores()

        indicador = Indicador(
            self.conteudo,
            "Receita total",
            moeda(dados["receita"])
        )
        indicador.pack(fill="x", pady=5)

        cartao = Cartao(
            self.conteudo,
            "Aguardando pagamento"
        )
        cartao.pack(fill="x", pady=15)

        self.tabela = Tabela(
            cartao.corpo,
            (
                ("numero", "Prontuário", 100),
                ("animal", "Paciente", 160),
                ("tutor", "Tutor", 200),
                ("veterinario", "Veterinário", 160)
            ),
            altura=5
        )
        self.tabela.pack(fill="x")

        self.tabela.tree.bind(
            "<<TreeviewSelect>>",
            self.selecionar
        )

        self.area_pagamento = ctk.CTkFrame(
            self.conteudo, fg_color="transparent"
        )
        self.area_pagamento.pack(fill="x")

        self.atualizar()

    def atualizar(self):
        self.tabela.limpar()

        for p in (
            self.clinica.prontuarios
            .listar_aguardando_pagamento()
        ):
            self.tabela.inserir(
                (
                    p.numero,
                    p.animal.nome,
                    p.tutor.nome,
                    p.veterinario
                ),
                identificador=str(p.numero)
            )

        numero = self.app.prontuario_selecionado

        if (
            numero is not None
            and self.tabela.tree.exists(str(numero))
        ):
            self.tabela.tree.selection_set(str(numero))
            self.selecionar()

    def selecionar(self, evento=None):
        item = self.tabela.selecionado()

        if item is None:
            return

        numero = int(item[0])

        self.prontuario = (
            self.clinica.prontuarios.obter_prontuario(numero)
        )

        self.criar_pagamento()

    def criar_pagamento(self):
        for widget in self.area_pagamento.winfo_children():
            widget.destroy()

        p = self.prontuario

        cartao = Cartao(
            self.area_pagamento,
            f"Pagamento — Prontuário #{p.numero:04d}"
        )
        cartao.pack(fill="x", pady=10)

        ctk.CTkLabel(
            cartao.corpo,
            text=f"Paciente: {p.animal.nome}",
            font=(Tema.FONTE, 18, "bold"),
            text_color=Tema.PRIMARIA
        ).pack(anchor="w", pady=5)

        try:
            total = self.clinica.financeiro.calcular_valor_atualizado(
                p.numero
            )

            procedimentos = p.valor_procedimentos()
            medicamentos = total - procedimentos

        except ValueError as erro:
            ctk.CTkLabel(
                cartao.corpo,
                text=str(erro),
                wraplength=650,
                text_color="#C44848"
            ).pack(anchor="w", pady=10)

            return

        resumo = ctk.CTkFrame(
            cartao.corpo,
            fg_color="#E5F1ED",
            corner_radius=10
        )
        resumo.pack(fill="x", pady=15)

        for descricao, valor in (
            ("Medicamentos", medicamentos),
            ("Procedimentos", procedimentos)
        ):
            linha = ctk.CTkFrame(
                resumo, fg_color="transparent"
            )
            linha.pack(fill="x", padx=15, pady=5)

            ctk.CTkLabel(
                linha,
                text=descricao,
                text_color=Tema.TEXTO
            ).pack(side="left")

            ctk.CTkLabel(
                linha,
                text=moeda(valor),
                text_color=Tema.TEXTO
            ).pack(side="right")

        ctk.CTkLabel(
            resumo,
            text=f"Total a pagar: {moeda(total)}",
            font=(Tema.FONTE, 24, "bold"),
            text_color=Tema.PRIMARIA
        ).pack(anchor="w", padx=15, pady=15)

        self.pagador = Campo(
            cartao.corpo,
            "Responsável pelo pagamento",
            valor=p.tutor.nome
        )
        self.pagador.pack(fill="x")

        ctk.CTkLabel(
            cartao.corpo,
            text="Forma de pagamento",
            text_color=Tema.TEXTO
        ).pack(anchor="w")

        self.forma = ctk.CTkComboBox(
            cartao.corpo,
            values=[f.value for f in FormaPagamento],
            state="readonly",
            command=self.alterar_forma
        )
        self.forma.pack(fill="x", pady=5)

        self.forma.set(FormaPagamento.PIX.value)

        self.parcelas = Campo(
            cartao.corpo,
            "Número de parcelas",
            valor="1"
        )
        self.parcelas.pack(fill="x")

        self.alterar_forma(self.forma.get())

        ctk.CTkLabel(
            cartao.corpo,
            text=(
                "Ao confirmar, o sistema registrará "
                "o pagamento, realizará a baixa FIFO "
                "e liberará o consultório."
            ),
            wraplength=650,
            justify="left",
            text_color=Tema.TEXTO_SECUNDARIO
        ).pack(anchor="w", pady=12)

        Botao(
            cartao.corpo,
            "Confirmar pagamento",
            self.finalizar
        ).pack(fill="x")

    def alterar_forma(self, valor):
        cartao = "cart" in valor.casefold()

        self.parcelas.entrada.configure(state="normal")

        if not cartao:
            self.parcelas.limpar()
            self.parcelas.entrada.insert(0, "1")
            self.parcelas.entrada.configure(
                state="disabled"
            )

    def finalizar(self):
        if self.prontuario is None:
            mensagem_erro("Selecione um prontuário.")
            return

        try:
            numero = self.prontuario.numero

            pagador = self.pagador.get().strip()

            if not pagador:
                raise ValueError(
                    "Informe o responsável pelo pagamento."
                )

            forma = FormaPagamento(self.forma.get())

            texto_parcelas = self.parcelas.get().strip()

            if not texto_parcelas.isdigit():
                raise ValueError(
                    "Informe um número válido de parcelas."
                )

            parcelas = int(texto_parcelas)

            if parcelas <= 0:
                raise ValueError(
                    "O número de parcelas deve ser positivo."
                )

            total = (
                self.clinica.financeiro
                .calcular_valor_atualizado(numero)
            )

            mensagem = (
                f"Paciente: {self.prontuario.animal.nome}\n"
                f"Pagador: {pagador}\n"
                f"Forma: {forma.value}\n"
                f"Parcelas: {parcelas}\n"
                f"Total: {moeda(total)}\n\n"
                "Confirmar pagamento e fechamento?"
            )

            if not confirmar(mensagem):
                return

            pagamento = self.clinica.finalizar_atendimento(
                numero,
                pagador,
                forma,
                parcelas
            )

            mensagem_sucesso(
                "Atendimento finalizado!\n\n"
                f"Valor pago: {moeda(pagamento.valor_total)}\n"
                "Consultório liberado."
            )

            self.app.prontuario_selecionado = None
            self.app.navegar("dashboard")

        except ValueError as erro:
            mensagem_erro(str(erro))