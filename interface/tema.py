import customtkinter as ctk
from tkinter import ttk


class Tema:
    PRIMARIA = "#174E47"
    SECUNDARIA = "#398B80"
    SUAVE = "#E5F1ED"

    FUNDO = "#F7F9F8"
    BRANCO = "#FFFFFF"
    BORDA = "#E2EAE6"

    TEXTO = "#243A36"
    TEXTO_SECUNDARIO = "#657C75"

    SUCESSO = "#26966C"
    ALERTA = "#C48C30"
    ERRO = "#B74848"
    INFO = "#4779B8"

    FONTE = "Segoe UI"


def configurar_tema():
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("green")


def configurar_tabelas():
    estilo = ttk.Style()

    estilo.theme_use("clam")

    estilo.configure(
        "Treeview",
        background=Tema.BRANCO,
        foreground=Tema.TEXTO,
        fieldbackground=Tema.BRANCO,
        rowheight=36,
        font=(Tema.FONTE, 10),
        borderwidth=0
    )

    estilo.configure(
        "Treeview.Heading",
        background=Tema.SUAVE,
        foreground=Tema.PRIMARIA,
        font=(Tema.FONTE, 10, "bold"),
        relief="flat",
        padding=10
    )

    estilo.map(
        "Treeview",
        background=[("selected", Tema.SECUNDARIA)],
        foreground=[("selected", Tema.BRANCO)]
    )