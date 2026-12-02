import customtkinter as ctk

from interface.tema import Tema

from interface.componentes import (
    Pagina,
    Cartao,
    Botao,
    data_hora
)


class TelaConsultorios(Pagina):

    def __init__(self, master, app):
        super().__init__(
            master,
            app,
            "Consultórios",
            "Acompanhe a ocupação e os atendimentos ativos."
        )

        self.grade = ctk.CTkFrame(
            self.conteudo,
            fg_color="transparent"
        )

        self.grade.pack(fill="both", expand=True)

        self.atualizar()

    def atualizar(self):
        for widget in self.grade.winfo_children():
            widget.destroy()

        for coluna in range(2):
            self.grade.grid_columnconfigure(
                coluna,
                weight=1,
                uniform="consultorios"
            )

        for i, consultorio in enumerate(
            self.clinica.atendimento.listar_consultorios()
        ):
            cartao = Cartao(
                self.grade,
                f"Consultório {consultorio.numero:02d}"
            )

            cartao.grid(
                row=i // 2,
                column=i % 2,
                sticky="nsew",
                padx=6,
                pady=6
            )

            if consultorio.esta_livre():
                self.exibir_livre(cartao)

            else:
                self.exibir_ocupado(
                    cartao,
                    consultorio
                )

    def exibir_livre(self, cartao):
        ctk.CTkLabel(
            cartao.corpo,
            text="Disponível",
            text_color=Tema.SUCESSO,
            font=(Tema.FONTE, 18, "bold")
        ).pack(anchor="w")

        ctk.CTkLabel(
            cartao.corpo,
            text="Aguardando próximo paciente.",
            text_color=Tema.TEXTO_SECUNDARIO
        ).pack(anchor="w", pady=10)

        Botao(
            cartao.corpo,
            "Ver fila de espera",
            lambda: self.app.navegar("atendimento"),
            variante="secundario"
        ).pack(fill="x")

    def exibir_ocupado(self, cartao, consultorio):
        atendimento = consultorio.atendimento

        prontuario = (
            self.clinica.buscar_prontuario_consultorio(
                consultorio.numero
            )
        )

        ctk.CTkLabel(
            cartao.corpo,
            text="Ocupado",
            text_color=Tema.ALERTA,
            font=(Tema.FONTE, 18, "bold")
        ).pack(anchor="w")

        informacoes = (
            f"Paciente: {atendimento.animal.nome}",
            f"Tutor: {atendimento.tutor.nome}",
            f"Prioridade: {atendimento.prioridade}",
            f"Queixa: {atendimento.queixa}",
            f"Chegada: {data_hora(atendimento.data_chegada)}"
        )

        for texto in informacoes:
            ctk.CTkLabel(
                cartao.corpo,
                text=texto,
                text_color=Tema.TEXTO,
                wraplength=300,
                justify="left"
            ).pack(anchor="w", pady=2)

        if prontuario is None:
            return

        ctk.CTkLabel(
            cartao.corpo,
            text=f"Veterinário: {prontuario.veterinario}",
            text_color=Tema.TEXTO
        ).pack(anchor="w")

        ctk.CTkLabel(
            cartao.corpo,
            text=f"Estado: {prontuario.estado.value}",
            text_color=Tema.SECUNDARIA,
            font=(Tema.FONTE, 12, "bold")
        ).pack(anchor="w", pady=8)

        if prontuario.esta_aberto():
            Botao(
                cartao.corpo,
                "Realizar diagnóstico",
                lambda n=prontuario.numero:
                    self.app.abrir_prontuario(
                        n,
                        "diagnostico"
                    )
            ).pack(fill="x", pady=3)

        Botao(
            cartao.corpo,
            "Ver prontuário",
            lambda n=prontuario.numero:
                self.app.abrir_prontuario(
                    n,
                    "prontuarios"
                ),
            variante="secundario"
        ).pack(fill="x", pady=3)

        if prontuario.recebeu_alta():
            Botao(
                cartao.corpo,
                "Realizar pagamento",
                lambda n=prontuario.numero:
                    self.app.abrir_prontuario(
                        n,
                        "financeiro"
                    )
            ).pack(fill="x", pady=3)