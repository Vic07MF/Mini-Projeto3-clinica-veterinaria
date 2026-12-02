import customtkinter as ctk

from interface.tema import (
    Tema,
    configurar_tema,
    configurar_tabelas
)

from interface.componentes import Pagina
from servicos.clinica import Clinica
from servicos.dados_demo import carregar_dados_demo


class BeliApp(ctk.CTk):

    def __init__(self, demonstracao=False):
        configurar_tema()

        super().__init__()

        self.title("Beli — Sistema de Gestão Veterinária")
        self.geometry("1280x800")
        self.minsize(1000, 650)
        self.configure(fg_color=Tema.FUNDO)

        configurar_tabelas()

        self.clinica = Clinica(
            quantidade_consultorios=3
        )

        self.demonstracao = demonstracao

        if demonstracao:
            carregar_dados_demo(self.clinica)

        self.prontuario_selecionado = None

        self.pagina_atual = None
        self.nome_pagina_atual = None

        self.botoes_menu = {}
        self.paginas = {}

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.criar_menu()
        self.criar_area_principal()
        self.registrar_paginas()

        self.navegar("dashboard")

    def criar_menu(self):
        self.menu = ctk.CTkFrame(
            self,
            width=230,
            corner_radius=0,
            fg_color=Tema.PRIMARIA
        )

        self.menu.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        self.menu.grid_propagate(False)

        marca = ctk.CTkFrame(
            self.menu,
            fg_color="transparent"
        )

        marca.pack(
            fill="x",
            padx=24,
            pady=(25, 30)
        )

        ctk.CTkLabel(
            marca,
            text="beli.",
            font=(Tema.FONTE, 42, "bold"),
            text_color=Tema.BRANCO
        ).pack(anchor="w")

        ctk.CTkLabel(
            marca,
            text="Gestão veterinária",
            font=(Tema.FONTE, 12),
            text_color="#B8D9D0"
        ).pack(anchor="w")

        itens = (
            ("dashboard", "Visão geral"),
            ("cadastro", "Tutores e animais"),
            ("atendimento", "Atendimentos"),
            ("consultorios", "Consultórios"),
            ("diagnostico", "Diagnóstico"),
            ("estoque", "Estoque"),
            ("prontuarios", "Prontuários"),
            ("financeiro", "Financeiro"),
            ("historico", "Histórico")
        )

        for chave, titulo in itens:
            botao = ctk.CTkButton(
                self.menu,
                text=titulo,
                anchor="w",
                height=42,
                corner_radius=8,
                fg_color="transparent",
                hover_color=Tema.SECUNDARIA,
                text_color=Tema.BRANCO,
                font=(Tema.FONTE, 13),
                command=lambda c=chave: self.navegar(c)
            )

            botao.pack(
                fill="x",
                padx=14,
                pady=3
            )

            self.botoes_menu[chave] = botao

        rodape = ctk.CTkFrame(
            self.menu,
            fg_color="transparent"
        )

        rodape.pack(
            side="bottom",
            fill="x",
            padx=20,
            pady=20
        )

        ctk.CTkLabel(
            rodape,
            text=(
                "Modo demonstração"
                if self.demonstracao
                else "Ambiente de gestão"
            ),
            text_color="#B8D9D0",
            font=(Tema.FONTE, 11)
        ).pack(anchor="w")

        ctk.CTkLabel(
            rodape,
            text="Beli v1.0",
            text_color=Tema.BRANCO,
            font=(Tema.FONTE, 12, "bold")
        ).pack(anchor="w")

        ctk.CTkLabel(
            rodape,
            text="Inspirado em Bella e Lili",
            text_color="#B8D9D0",
            font=(Tema.FONTE, 10)
        ).pack(anchor="w")

    def criar_area_principal(self):
        self.area_principal = ctk.CTkFrame(
            self,
            fg_color=Tema.FUNDO,
            corner_radius=0
        )

        self.area_principal.grid(
            row=0,
            column=1,
            sticky="nsew"
        )

    def registrar_paginas(self):
        from interface.dashboard import Dashboard
        from interface.cadastro import TelaCadastro
        from interface.atendimento import TelaAtendimento
        from interface.consultorios import TelaConsultorios
        from interface.diagnostico import TelaDiagnostico
        from interface.estoque import TelaEstoque
        from interface.prontuarios import TelaProntuarios
        from interface.financeiro import TelaFinanceiro
        from interface.historico import TelaHistorico

        self.paginas = {
            "dashboard": Dashboard,
            "cadastro": TelaCadastro,
            "atendimento": TelaAtendimento,
            "consultorios": TelaConsultorios,
            "diagnostico": TelaDiagnostico,
            "estoque": TelaEstoque,
            "prontuarios": TelaProntuarios,
            "financeiro": TelaFinanceiro,
            "historico": TelaHistorico
        }

    def navegar(self, nome):
        if self.pagina_atual is not None:
            self.pagina_atual.destroy()

        for chave, botao in self.botoes_menu.items():
            botao.configure(
                fg_color=(
                    Tema.SECUNDARIA
                    if chave == nome
                    else "transparent"
                )
            )

        classe = self.paginas.get(nome)

        if classe is None:
            self.pagina_atual = Pagina(
                self.area_principal,
                self,
                "Módulo em desenvolvimento",
                "Esta tela será implementada em seguida."
            )
        else:
            self.pagina_atual = classe(
                self.area_principal,
                self
            )

        self.pagina_atual.pack(
            fill="both",
            expand=True
        )

        self.nome_pagina_atual = nome

    def atualizar_pagina(self):
        if self.pagina_atual is not None:
            self.pagina_atual.atualizar()

    def abrir_prontuario(self, numero, destino):
        self.prontuario_selecionado = numero
        self.navegar(destino)