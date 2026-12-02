import customtkinter as ctk

from datetime import date
from modelos.estoque import CategoriaProduto

from interface.componentes import (
    Pagina, Cartao, Botao, Tabela,
    Formulario, Indicador, moeda,
    mensagem_erro, mensagem_sucesso
)


class TelaEstoque(Pagina):

    def __init__(self, master, app):
        super().__init__(
            master, app,
            "Estoque",
            "Gerencie produtos, lotes, validade e inventário."
        )

        self.servico = self.clinica.estoque
        self.codigo_selecionado = None

        grade = ctk.CTkFrame(
            self.conteudo, fg_color="transparent"
        )
        grade.pack(fill="x")

        self.indicadores = {}

        for i, (chave, titulo) in enumerate((
            ("produtos", "Produtos"),
            ("unidades_estoque", "Unidades"),
            ("alertas_estoque", "Alertas")
        )):
            grade.grid_columnconfigure(i, weight=1)

            indicador = Indicador(grade, titulo)
            indicador.grid(
                row=0, column=i,
                sticky="nsew", padx=5
            )
            self.indicadores[chave] = indicador

        cartao = Cartao(self.conteudo, "Produtos")
        cartao.pack(fill="x", pady=15)

        barra = ctk.CTkFrame(
            cartao.corpo, fg_color="transparent"
        )
        barra.pack(fill="x", pady=10)

        for texto, comando in (
            ("+ Produto", self.novo_produto),
            ("+ Lote", self.novo_lote),
            ("Ajustar inventário", self.ajustar),
            ("Verificar validade", self.verificar_validade)
        ):
            Botao(barra, texto, comando).pack(
                side="left", padx=3
            )

        self.tabela = Tabela(
            cartao.corpo,
            (
                ("codigo", "Código", 90),
                ("nome", "Produto", 220),
                ("categoria", "Categoria", 120),
                ("quantidade", "Quantidade", 90),
                ("minimo", "Mínimo", 70),
                ("situacao", "Situação", 120)
            )
        )
        self.tabela.pack(fill="x")

        self.tabela.tree.bind(
            "<<TreeviewSelect>>",
            self.selecionar_produto
        )

        lotes = Cartao(
            self.conteudo,
            "Lotes — ordem FIFO de compra"
        )
        lotes.pack(fill="x", pady=10)

        self.tabela_lotes = Tabela(
            lotes.corpo,
            (
                ("codigo", "Lote", 90),
                ("fornecedor", "Fornecedor", 150),
                ("compra", "Compra", 100),
                ("validade", "Validade", 100),
                ("custo", "Custo", 90),
                ("venda", "Venda", 90),
                ("quantidade", "Qtd.", 65)
            ),
            altura=6
        )
        self.tabela_lotes.pack(fill="x")

        self.atualizar()

    def novo_produto(self):
        janela = Formulario(
            self, "Cadastrar produto"
        )

        codigo = janela.adicionar_campo("Código")
        nome = janela.adicionar_campo("Nome")

        categoria = janela.adicionar_selecao(
            "Categoria",
            [c.value for c in CategoriaProduto]
        )

        minimo = janela.adicionar_campo(
            "Quantidade mínima", valor="5"
        )

        def salvar():
            try:
                self.servico.cadastrar_produto(
                    codigo.get(),
                    nome.get(),
                    CategoriaProduto(categoria.get()),
                    int(minimo.get())
                )
                janela.destroy()
                self.atualizar()

            except ValueError as erro:
                mensagem_erro(str(erro))

        janela.adicionar_botao("Cadastrar", salvar)

    def novo_lote(self):
        codigo = self.codigo_selecionado

        if codigo is None:
            mensagem_erro("Selecione um produto.")
            return

        janela = Formulario(
            self, f"Adicionar lote — {codigo}",
            altura=680
        )

        fornecedor = janela.adicionar_campo("Fornecedor")
        compra = janela.adicionar_campo("Preço de compra")
        venda = janela.adicionar_campo("Preço de venda")

        data_compra = janela.adicionar_campo(
            "Data de compra (AAAA-MM-DD)",
            valor=date.today().isoformat()
        )

        validade = janela.adicionar_campo(
            "Validade (AAAA-MM-DD ou vazio)"
        )

        quantidade = janela.adicionar_campo("Quantidade")

        def salvar():
            try:
                texto_quantidade = quantidade.get().strip()

                if not texto_quantidade.isdecimal():
                    raise ValueError(
                        "Informe uma quantidade inteira positiva."
                    )

                if int(texto_quantidade) <= 0:
                    raise ValueError(
                        "A quantidade deve ser maior que zero."
                    )

                self.servico.adicionar_lote(
                    codigo,
                    fornecedor.get(),
                    compra.get().replace(",", "."),
                    venda.get().replace(",", "."),
                    date.fromisoformat(data_compra.get()),
                    date.fromisoformat(validade.get())
                    if validade.get() else None,
                    int(texto_quantidade)
                )

                janela.destroy()
                self.atualizar()

            except ValueError as erro:
                mensagem_erro(str(erro))

        janela.adicionar_botao("Adicionar lote", salvar)

    def selecionar_produto(self, evento=None):
        codigo = self.tabela.id_selecionado()

        if codigo is not None:
            self.codigo_selecionado = codigo
            self.atualizar_lotes()

    def atualizar_lotes(self):
        self.tabela_lotes.limpar()

        if self.codigo_selecionado is None:
            return

        for lote in self.servico.listar_lotes(
            self.codigo_selecionado
        ):
            self.tabela_lotes.inserir((
                lote.codigo,
                lote.fornecedor,
                lote.data_compra.strftime("%d/%m/%Y"),
                lote.data_validade.strftime("%d/%m/%Y")
                if lote.data_validade else "-",
                moeda(lote.preco_compra),
                moeda(lote.preco_venda),
                lote.quantidade
            ))

    def ajustar(self):
        codigo = self.codigo_selecionado

        if codigo is None:
            mensagem_erro("Selecione um produto.")
            return

        item = self.tabela_lotes.selecionado()

        if item is None:
            mensagem_erro("Selecione o lote que deseja ajustar.")
            return

        codigo_lote = item[0]

        lote = self.servico.buscar_lote(
            codigo, codigo_lote
        )

        if lote is None:
            mensagem_erro("Lote não encontrado.")
            return

        janela = Formulario(
            self,
            f"Ajustar inventário — {codigo_lote}",
            altura=420
        )

        quantidade = janela.adicionar_campo(
            "Quantidade física encontrada",
            valor=str(lote.quantidade)
        )

        motivo = janela.adicionar_campo("Motivo")

        def salvar():
            try:
                texto = quantidade.get().strip()

                if not texto.isdigit():
                    raise ValueError(
                        "Informe uma quantidade inteira não negativa."
                    )

                self.servico.ajustar_inventario(
                    codigo,
                    codigo_lote,
                    int(texto),
                    motivo.get()
                )

                janela.destroy()
                self.atualizar()

                mensagem_sucesso(
                    "Inventário ajustado com sucesso."
                )

            except ValueError as erro:
                mensagem_erro(str(erro))

        janela.adicionar_botao(
            "Confirmar ajuste", salvar
        )

    def verificar_validade(self):
        quantidade = self.servico.descartar_vencidos()

        self.atualizar()

        mensagem_sucesso(
            f"Verificação concluída.\n\n"
            f"Lotes vencidos descartados: {quantidade}.\n"
            "Consulte o histórico de perdas."
        )

    def atualizar(self):
        dados = self.clinica.indicadores()

        for chave, indicador in self.indicadores.items():
            indicador.definir_valor(dados[chave])

        self.tabela.limpar()

        for produto in self.servico.listar_produtos():
            quantidade = produto.quantidade_disponivel()

            situacao = (
                "Estoque baixo"
                if produto.estoque_baixo()
                else "Normal"
            )

            self.tabela.inserir(
                (
                    produto.codigo,
                    produto.nome,
                    produto.categoria.value,
                    quantidade,
                    produto.estoque_minimo,
                    situacao
                ),
                identificador=produto.codigo
            )

        if (
            self.codigo_selecionado
            and self.tabela.tree.exists(
                self.codigo_selecionado
            )
        ):
            self.tabela.tree.selection_set(
                self.codigo_selecionado
            )

        self.atualizar_lotes()