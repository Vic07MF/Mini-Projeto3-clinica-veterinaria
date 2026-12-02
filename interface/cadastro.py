import customtkinter as ctk

from interface.tema import Tema

from interface.componentes import (
    Pagina,
    Cartao,
    Botao,
    Tabela,
    Formulario,
    confirmar,
    mensagem_erro,
    mensagem_sucesso
)


class TelaCadastro(Pagina):

    def __init__(self, master, app):
        super().__init__(
            master,
            app,
            "Tutores e animais",
            "Gerencie os responsáveis e pacientes da clínica."
        )

        self.cpf_selecionado = None

        self.criar_tutores()
        self.criar_animais()

        self.atualizar()

    def criar_tutores(self):
        cartao = Cartao(
            self.conteudo,
            "Tutores cadastrados"
        )

        cartao.pack(fill="x", pady=5)

        barra = ctk.CTkFrame(
            cartao.corpo,
            fg_color="transparent"
        )

        barra.pack(fill="x", pady=(0, 12))

        self.busca = ctk.CTkEntry(
            barra,
            placeholder_text="Buscar por nome ou CPF",
            height=38
        )

        self.busca.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 10)
        )

        self.busca.bind(
            "<KeyRelease>",
            lambda evento: self.atualizar_tutores()
        )

        Botao(
            barra,
            "+ Novo tutor",
            self.novo_tutor
        ).pack(side="left", padx=3)

        Botao(
            barra,
            "Remover",
            self.remover_tutor,
            variante="perigo"
        ).pack(side="left", padx=3)

        self.tabela_tutores = Tabela(
            cartao.corpo,
            (
                ("nome", "Nome", 220),
                ("cpf", "CPF", 140),
                ("telefone", "Telefone", 150),
                ("animais", "Animais", 80)
            )
        )

        self.tabela_tutores.pack(fill="x")

        self.tabela_tutores.tree.bind(
            "<<TreeviewSelect>>",
            self.selecionar_tutor
        )

    def criar_animais(self):
        cartao = Cartao(
            self.conteudo,
            "Animais do tutor"
        )

        cartao.pack(fill="x", pady=15)

        self.label_tutor = ctk.CTkLabel(
            cartao.corpo,
            text="Selecione um tutor na tabela acima.",
            text_color=Tema.TEXTO_SECUNDARIO
        )

        self.label_tutor.pack(anchor="w")

        barra = ctk.CTkFrame(
            cartao.corpo,
            fg_color="transparent"
        )

        barra.pack(fill="x", pady=10)

        Botao(
            barra,
            "+ Novo animal",
            self.novo_animal
        ).pack(side="left", padx=3)

        Botao(
            barra,
            "Remover animal",
            self.remover_animal,
            variante="perigo"
        ).pack(side="left", padx=3)

        self.busca_animal = ctk.CTkEntry(
            barra,
            placeholder_text="Buscar animal",
            height=38
        )

        self.busca_animal.pack(
            side="right",
            fill="x",
            expand=True,
            padx=10
        )

        self.busca_animal.bind(
            "<KeyRelease>",
            lambda evento: self.atualizar_animais()
        )

        self.tabela_animais = Tabela(
            cartao.corpo,
            (
                ("nome", "Nome", 160),
                ("especie", "Espécie", 120),
                ("raca", "Raça", 160),
                ("idade", "Idade", 80)
            ),
            altura=6
        )

        self.tabela_animais.pack(fill="x")

    def atualizar_tutores(self):
        termo = self.busca.get().strip().casefold()

        cpf_busca = "".join(
            c for c in termo if c.isdigit()
        )

        self.tabela_tutores.limpar()

        for tutor in self.clinica.cadastro.listar_tutores():
            corresponde = (
                termo in tutor.nome.casefold()
                or (
                    cpf_busca
                    and cpf_busca in tutor.cpf
                )
            )

            if corresponde:
                self.tabela_tutores.inserir(
                    (
                        tutor.nome,
                        tutor.cpf,
                        tutor.telefone,
                        len(tutor.animais)
                    ),
                    identificador=tutor.cpf
                )

        if (
            self.cpf_selecionado
            and self.tabela_tutores.tree.exists(
                self.cpf_selecionado
            )
        ):
            self.tabela_tutores.tree.selection_set(
                self.cpf_selecionado
            )

    def selecionar_tutor(self, evento=None):
        cpf = self.tabela_tutores.id_selecionado()

        if cpf is None:
            return

        self.cpf_selecionado = cpf

        self.atualizar_animais()

    def atualizar_animais(self):
        self.tabela_animais.limpar()

        if self.cpf_selecionado is None:
            self.label_tutor.configure(
                text="Selecione um tutor."
            )
            return

        tutor = self.clinica.cadastro.buscar_tutor(
            self.cpf_selecionado
        )

        if tutor is None:
            self.cpf_selecionado = None
            return

        self.label_tutor.configure(
            text=f"Tutor: {tutor.nome}"
        )

        termo = (
            self.busca_animal.get()
            .strip()
            .casefold()
        )

        for animal in tutor.animais:
            if termo in animal.nome.casefold():
                self.tabela_animais.inserir(
                    (
                        animal.nome,
                        animal.especie,
                        animal.raca,
                        animal.idade
                    )
                )

    def novo_tutor(self):
        janela = Formulario(
            self,
            "Cadastrar tutor",
            altura=420
        )

        nome = janela.adicionar_campo("Nome completo")
        cpf = janela.adicionar_campo("CPF")
        telefone = janela.adicionar_campo("Telefone")

        def salvar():
            try:
                tutor = self.clinica.cadastrar_tutor(
                    nome.get(),
                    cpf.get(),
                    telefone.get()
                )

                self.cpf_selecionado = tutor.cpf

                janela.destroy()
                self.atualizar()

                mensagem_sucesso(
                    "Tutor cadastrado com sucesso."
                )

            except ValueError as erro:
                mensagem_erro(str(erro))

        janela.adicionar_botao("Cadastrar", salvar)

    def novo_animal(self):
        if self.cpf_selecionado is None:
            mensagem_erro("Selecione um tutor.")
            return

        cpf = self.cpf_selecionado

        janela = Formulario(
            self,
            "Cadastrar animal"
        )

        nome = janela.adicionar_campo("Nome")

        especie = janela.adicionar_selecao(
            "Espécie",
            [
                "Canina",
                "Felina",
                "Ave",
                "Roedor",
                "Réptil",
                "Outra"
            ]
        )

        raca = janela.adicionar_campo("Raça")
        idade = janela.adicionar_campo("Idade em anos")

        def salvar():
            try:
                self.clinica.cadastrar_animal(
                    cpf,
                    nome.get(),
                    especie.get(),
                    raca.get(),
                    float(idade.get().replace(",", "."))
                )

                janela.destroy()
                self.atualizar()

                mensagem_sucesso(
                    "Animal cadastrado com sucesso."
                )

            except ValueError as erro:
                mensagem_erro(str(erro))

        janela.adicionar_botao("Cadastrar", salvar)

    def remover_tutor(self):
        if self.cpf_selecionado is None:
            mensagem_erro("Selecione um tutor.")
            return

        if not confirmar(
            "Remover este tutor e seus animais?"
        ):
            return

        try:
            self.clinica.remover_tutor(
                self.cpf_selecionado
            )

            self.cpf_selecionado = None

            self.atualizar()

        except ValueError as erro:
            mensagem_erro(str(erro))

    def remover_animal(self):
        selecionado = self.tabela_animais.selecionado()

        if selecionado is None:
            mensagem_erro("Selecione um animal.")
            return

        nome = selecionado[0]

        if not confirmar(f"Remover {nome}?"):
            return

        try:
            self.clinica.remover_animal(
                self.cpf_selecionado,
                nome
            )

            self.atualizar()

        except ValueError as erro:
            mensagem_erro(str(erro))

    def atualizar(self):
        self.atualizar_tutores()
        self.atualizar_animais()