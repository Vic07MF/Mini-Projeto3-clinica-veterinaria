import customtkinter as ctk

from interface.componentes import (
    Pagina, Cartao, Tabela,
    Botao, moeda, mensagem_erro
)


class TelaHistorico(Pagina):

    def __init__(self, master, app):
        super().__init__(
            master, app,
            "Histórico",
            "Consulte atendimentos e movimentações da clínica."
        )

        self.abas = ctk.CTkTabview(
            self.conteudo,
            fg_color="#FFFFFF",
            segmented_button_fg_color="#E5F1ED",
            segmented_button_selected_color="#174E47",
            segmented_button_selected_hover_color="#398B80",
            segmented_button_unselected_color="#E5F1ED",
            segmented_button_unselected_hover_color="#BBDDD5",
            text_color=("#243A36", "#243A36"),
            text_color_disabled="#888888"
        )

        self.abas._segmented_button.configure(
            text_color="#243A36",
            selected_color="#A5D4C8",
            selected_hover_color="#BBDDD5"
        )
        self.abas.pack(fill="both", expand=True)

        self.abas.add("Atendimentos")
        self.abas.add("Pagamentos")
        self.abas.add("Consumos")
        self.abas.add("Perdas")
        self.abas.add("Ajustes")

        self.criar_atendimentos()

        self.criar_registros(
            "Pagamentos",
            self.clinica.financeiro.listar_pagamentos()
        )

        self.criar_registros(
            "Consumos",
            self.clinica.financeiro.listar_consumos()
        )

        self.criar_registros(
            "Perdas",
            self.clinica.estoque.listar_perdas()
        )

        self.criar_registros(
            "Ajustes",
            self.clinica.estoque.listar_ajustes()
        )

    def criar_atendimentos(self):
        aba = self.abas.tab("Atendimentos")

        self.busca = ctk.CTkEntry(
            aba,
            placeholder_text="Buscar paciente, tutor ou CPF",
            height=38
        )
        self.busca.pack(fill="x", pady=10)

        self.tabela = Tabela(
            aba,
            (
                ("numero", "Nº", 65),
                ("animal", "Paciente", 130),
                ("tutor", "Tutor", 160),
                ("veterinario", "Veterinário", 150),
                ("estado", "Estado", 130)
            ),
            altura=12
        )
        self.tabela.pack(fill="x")

        self.busca.bind(
            "<KeyRelease>",
            lambda evento: self.atualizar()
        )

        Botao(
            aba,
            "Consultar prontuário",
            self.abrir
        ).pack(anchor="w", pady=12)

        self.atualizar()

    def atualizar(self):
        termo = self.busca.get().casefold().strip()

        self.tabela.limpar()

        for p in self.clinica.prontuarios.listar_prontuarios():
            texto = (
                f"{p.animal.nome} "
                f"{p.tutor.nome} "
                f"{p.tutor.cpf}"
            ).casefold()

            if termo in texto:
                self.tabela.inserir((
                    p.numero,
                    p.animal.nome,
                    p.tutor.nome,
                    p.veterinario,
                    p.estado.value
                ))

    def abrir(self):
        item = self.tabela.selecionado()

        if item is None:
            mensagem_erro("Selecione um prontuário.")
            return

        self.app.abrir_prontuario(
            int(item[0]), "prontuarios"
        )

    def criar_registros(self, titulo, registros):
        aba = self.abas.tab(titulo)

        if titulo == "Pagamentos":
            colunas = (
                ("numero", "Nº", 60),
                ("prontuario", "Prontuário", 90),
                ("animal", "Paciente", 100),
                ("pagador", "Pagador", 180),
                ("forma", "Forma", 80),
                ("parcelas", "Parcelas", 70),
                ("total", "Total", 100),
                ("data", "Data", 130)
            )

            def converter(r):
                return (
                    r.numero,
                    r.numero_prontuario,
                    r.nome_animal,
                    r.pagador,
                    r.forma.value,
                    r.parcelas,
                    moeda(r.valor_total),
                    r.data_pagamento.strftime("%d/%m/%Y %H:%M")
                )

        elif titulo == "Consumos":
            colunas = (
                ("prontuario", "Prontuário", 80),
                ("tutor", "Tutor", 150),
                ("animal", "Paciente", 90),
                ("produto", "Produto", 180),
                ("lote", "Lote", 90),
                ("quantidade", "Qtd.", 60),
                ("total", "Total", 90)
            )

            def converter(r):
                return (
                    r.numero_prontuario,
                    r.nome_tutor,
                    r.nome_animal,
                    r.nome_produto,
                    r.codigo_lote,
                    r.quantidade,
                    moeda(r.valor_total)
                )

        elif titulo == "Perdas":
            colunas = (
                ("produto", "Produto", 180),
                ("lote", "Lote", 90),
                ("quantidade", "Qtd.", 70),
                ("motivo", "Motivo", 200),
                ("valor", "Valor da perda", 110),
                ("data", "Data", 130)
            )

            def converter(r):
                return (
                    r.nome_produto,
                    r.codigo_lote,
                    r.quantidade,
                    r.motivo,
                    moeda(r.valor_perda),
                    r.data_registro.strftime("%d/%m/%Y %H:%M")
                )

        elif titulo == "Ajustes":
            colunas = (
                ("produto", "Produto", 90),
                ("lote", "Lote", 90),
                ("anterior", "Anterior", 80),
                ("nova", "Nova", 80),
                ("diferenca", "Diferença", 80),
                ("motivo", "Motivo", 200),
                ("data", "Data", 130)
            )

            def converter(r):
                return (
                    r.codigo_produto,
                    r.codigo_lote,
                    r.quantidade_anterior,
                    r.quantidade_nova,
                    r.diferenca,
                    r.motivo,
                    r.data_registro.strftime("%d/%m/%Y %H:%M")
                )

        else:
            return

        tabela = Tabela(
            aba,
            colunas,
            altura=12
        )
        tabela.pack(fill="x", pady=10)

        quantidade = 0

        for registro in registros:
            tabela.inserir(converter(registro))
            quantidade += 1

        ctk.CTkLabel(
            aba,
            text=f"Total de registros: {quantidade}"
        ).pack(anchor="w", pady=10)