import customtkinter as ctk

from tkinter import ttk, messagebox
from interface.tema import Tema


def moeda(valor):
    texto = f"{valor:,.2f}"

    texto = (
        texto.replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )

    return f"R$ {texto}"


def data_hora(valor):
    if valor is None:
        return "-"

    return valor.strftime("%d/%m/%Y %H:%M")


def mensagem_sucesso(texto):
    messagebox.showinfo("Beli", texto)


def mensagem_erro(texto):
    messagebox.showerror("Beli", texto)


def confirmar(texto):
    return messagebox.askyesno("Beli", texto)


class Pagina(ctk.CTkScrollableFrame):

    def __init__(self, master, app, titulo, descricao):
        super().__init__(
            master,
            fg_color=Tema.FUNDO,
            corner_radius=0
        )

        self.app = app
        self.clinica = app.clinica

        self.grid_columnconfigure(0, weight=1)

        cabecalho = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        cabecalho.pack(
            fill="x",
            padx=24,
            pady=(20, 15)
        )

        ctk.CTkLabel(
            cabecalho,
            text="BELI  /  GESTÃO VETERINÁRIA",
            font=(Tema.FONTE, 11, "bold"),
            text_color=Tema.SECUNDARIA
        ).pack(anchor="w")

        ctk.CTkLabel(
            cabecalho,
            text=titulo,
            font=(Tema.FONTE, 30, "bold"),
            text_color=Tema.TEXTO
        ).pack(anchor="w", pady=(5, 0))

        ctk.CTkLabel(
            cabecalho,
            text=descricao,
            font=(Tema.FONTE, 13),
            text_color=Tema.TEXTO_SECUNDARIO,
            wraplength=750,
            justify="left"
        ).pack(anchor="w")

        self.conteudo = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        self.conteudo.pack(
            fill="both",
            expand=True,
            padx=24,
            pady=(0, 24)
        )

    def atualizar(self):
        pass


class Cartao(ctk.CTkFrame):

    def __init__(self, master, titulo=None):
        super().__init__(
            master,
            fg_color=Tema.BRANCO,
            border_width=1,
            border_color=Tema.BORDA,
            corner_radius=12
        )

        if titulo:
            ctk.CTkLabel(
                self,
                text=titulo,
                font=(Tema.FONTE, 17, "bold"),
                text_color=Tema.TEXTO
            ).pack(
                anchor="w",
                padx=18,
                pady=(15, 8)
            )

        self.corpo = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        self.corpo.pack(
            fill="both",
            expand=True,
            padx=18,
            pady=15
        )


class Indicador(ctk.CTkFrame):

    def __init__(
        self,
        master,
        titulo,
        valor="0",
        cor=Tema.PRIMARIA
    ):
        super().__init__(
            master,
            fg_color=Tema.BRANCO,
            border_width=1,
            border_color=Tema.BORDA,
            corner_radius=12
        )

        ctk.CTkLabel(
            self,
            text=titulo,
            text_color=Tema.TEXTO_SECUNDARIO,
            font=(Tema.FONTE, 12)
        ).pack(
            anchor="w",
            padx=18,
            pady=(15, 0)
        )

        self.valor = ctk.CTkLabel(
            self,
            text=str(valor),
            text_color=cor,
            font=(Tema.FONTE, 30, "bold")
        )

        self.valor.pack(
            anchor="w",
            padx=18,
            pady=(5, 15)
        )

    def definir_valor(self, valor):
        self.valor.configure(text=str(valor))


class Botao(ctk.CTkButton):

    def __init__(
        self,
        master,
        texto,
        comando,
        variante="primario",
        **kwargs
    ):
        cores = {
            "primario": (
                Tema.PRIMARIA,
                Tema.SECUNDARIA,
                Tema.BRANCO
            ),
            "secundario": (
                Tema.SUAVE,
                Tema.BORDA,
                Tema.PRIMARIA
            ),
            "perigo": (
                Tema.ERRO,
                "#963939",
                Tema.BRANCO
            )
        }

        fundo, hover, texto_cor = cores[variante]

        super().__init__(
            master,
            text=texto,
            command=comando,
            fg_color=fundo,
            hover_color=hover,
            text_color=texto_cor,
            font=(Tema.FONTE, 13, "bold"),
            height=38,
            corner_radius=8,
            **kwargs
        )


class Campo(ctk.CTkFrame):

    def __init__(
        self,
        master,
        titulo,
        placeholder="",
        valor=""
    ):
        super().__init__(
            master,
            fg_color="transparent"
        )

        ctk.CTkLabel(
            self,
            text=titulo,
            font=(Tema.FONTE, 12, "bold"),
            text_color=Tema.TEXTO
        ).pack(anchor="w")

        self.entrada = ctk.CTkEntry(
            self,
            height=36,
            placeholder_text=placeholder,
            border_color=Tema.BORDA,
            fg_color=Tema.BRANCO,
            text_color=Tema.TEXTO
        )

        self.entrada.pack(
            fill="x",
            pady=(4, 8)
        )

        if valor != "":
            self.entrada.insert(0, str(valor))

    def get(self):
        return self.entrada.get().strip()

    def limpar(self):
        self.entrada.delete(0, "end")


class Tabela(ctk.CTkFrame):

    def __init__(self, master, colunas, altura=8):
        super().__init__(
            master,
            fg_color=Tema.BRANCO
        )

        identificadores = tuple(
            coluna[0] for coluna in colunas
        )

        self.tree = ttk.Treeview(
            self,
            columns=identificadores,
            show="headings",
            height=altura,
            selectmode="browse"
        )

        for identificador, titulo, largura in colunas:
            self.tree.heading(
                identificador,
                text=titulo
            )

            self.tree.column(
                identificador,
                width=largura,
                minwidth=60,
                anchor="w"
            )

        scrollbar = ttk.Scrollbar(
            self,
            orient="vertical",
            command=self.tree.yview
        )

        self.tree.configure(
            yscrollcommand=scrollbar.set
        )

        self.tree.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        self.tree.tag_configure(
            "alternada",
            background=Tema.FUNDO
        )

    def limpar(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

    def inserir(self, valores, identificador=None):
        quantidade = len(self.tree.get_children())

        tags = (
            ("alternada",)
            if quantidade % 2
            else ()
        )

        return self.tree.insert(
            "",
            "end",
            iid=identificador,
            values=valores,
            tags=tags
        )

    def selecionado(self):
        selecao = self.tree.selection()

        if not selecao:
            return None

        return self.tree.item(
            selecao[0],
            "values"
        )

    def id_selecionado(self):
        selecao = self.tree.selection()

        if not selecao:
            return None

        return selecao[0]


class Formulario(ctk.CTkToplevel):

    def __init__(
        self,
        master,
        titulo,
        largura=460,
        altura=500
    ):
        super().__init__(master)

        self.title(f"Beli — {titulo}")
        self.geometry(f"{largura}x{altura}")
        self.configure(fg_color=Tema.FUNDO)

        self.transient(master.winfo_toplevel())
        self.grab_set()

        self.corpo = ctk.CTkScrollableFrame(
            self,
            fg_color=Tema.FUNDO
        )

        self.corpo.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )

        ctk.CTkLabel(
            self.corpo,
            text=titulo,
            font=(Tema.FONTE, 22, "bold"),
            text_color=Tema.PRIMARIA
        ).pack(
            anchor="w",
            pady=(0, 15)
        )

    def adicionar_campo(
        self,
        titulo,
        placeholder="",
        valor=""
    ):
        campo = Campo(
            self.corpo,
            titulo,
            placeholder,
            valor
        )

        campo.pack(fill="x")

        return campo

    def adicionar_selecao(self, titulo, valores):
        ctk.CTkLabel(
            self.corpo,
            text=titulo,
            text_color=Tema.TEXTO,
            font=(Tema.FONTE, 12, "bold")
        ).pack(anchor="w")

        selecao = ctk.CTkComboBox(
            self.corpo,
            values=valores,
            state="readonly",
            height=36,
            border_color=Tema.BORDA,
            button_color=Tema.SECUNDARIA
        )

        selecao.pack(
            fill="x",
            pady=(4, 12)
        )

        if valores:
            selecao.set(valores[0])

        return selecao

    def adicionar_botao(self, texto, comando):
        Botao(
            self.corpo,
            texto,
            comando
        ).pack(
            fill="x",
            pady=(15, 5)
        )