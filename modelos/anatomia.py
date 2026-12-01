
from estruturas.arvore import ArvoreNAria
from modelos.diagnostico import EstruturaAnatomica


def adicionar_categoria(raiz, nome, prefixo, itens):
    """Adiciona uma categoria e suas estruturas à árvore."""

    categoria = raiz.adicionar_filho(
        EstruturaAnatomica(nome)
    )

    for numero, item in enumerate(itens, start=1):
        codigo = f"{prefixo}{numero:02d}"

        categoria.adicionar_filho(
            EstruturaAnatomica(item, codigo)
        )

    return categoria


def criar_arvore_anatomica():
    """Cria a hierarquia padrão do exame físico."""

    arvore = ArvoreNAria(
        EstruturaAnatomica("Animal")
    )

    raiz = arvore.raiz

    adicionar_categoria(
        raiz,
        "Estado geral",
        "GER",
        (
            "Condição corporal",
            "Comportamento e consciência",
            "Hidratação",
            "Postura"
        )
    )

    adicionar_categoria(
        raiz,
        "Cabeça",
        "CAB",
        (
            "Olhos",
            "Ouvidos",
            "Nariz",
            "Boca e dentes",
            "Mucosas"
        )
    )

    adicionar_categoria(
        raiz,
        "Pele e pelagem",
        "PEL",
        (
            "Pele",
            "Pelagem",
            "Presença de parasitas",
            "Feridas e lesões"
        )
    )

    adicionar_categoria(
        raiz,
        "Sistema respiratório",
        "RES",
        (
            "Padrão respiratório",
            "Auscultação pulmonar"
        )
    )

    adicionar_categoria(
        raiz,
        "Sistema cardiovascular",
        "CAR",
        (
            "Auscultação cardíaca",
            "Pulso",
            "Perfusão capilar"
        )
    )

    adicionar_categoria(
        raiz,
        "Região abdominal",
        "ABD",
        (
            "Palpação abdominal",
            "Distensão abdominal",
            "Sensibilidade e dor"
        )
    )

    adicionar_categoria(
        raiz,
        "Sistema locomotor",
        "LOC",
        (
            "Membros anteriores",
            "Membros posteriores",
            "Articulações",
            "Coluna vertebral",
            "Marcha",
            "Patas e unhas"
        )
    )

    adicionar_categoria(
        raiz,
        "Região geniturinária",
        "GEN",
        (
            "Genitais externos",
            "Região perianal",
            "Glândulas mamárias"
        )
    )

    adicionar_categoria(
        raiz,
        "Sistema linfático",
        "LIN",
        (
            "Linfonodos palpáveis",
        )
    )

    return arvore
