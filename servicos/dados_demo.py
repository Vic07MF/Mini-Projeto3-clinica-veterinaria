
from datetime import date, timedelta

from modelos.estoque import CategoriaProduto


def carregar_dados_demo(clinica):
    """Carrega dados fictícios para demonstração."""

    if (
        clinica.cadastro.total_tutores() > 0
        or clinica.estoque.total_produtos() > 0
    ):
        raise ValueError(
            "Os dados demonstrativos exigem "
            "uma clínica vazia."
        )

    hoje = date.today()

    # TUTORES E ANIMAIS

    clinica.cadastrar_tutor(
        "Victória Maiorino",
        "11111111111",
        "19999990001"
    )

    clinica.cadastrar_animal(
        "11111111111",
        "Bella",
        "Canina",
        "SRD",
        6
    )

    clinica.cadastrar_animal(
        "11111111111",
        "Lili",
        "Canina",
        "Fox Paulista",
        13
    )

    clinica.cadastrar_tutor(
        "Anna Giulya Oliveira Pires",
        "22222222222",
        "19999990002"
    )

    clinica.cadastrar_animal(
        "22222222222",
        "Agnes",
        "Felina",
        "SRD",
        7
    )

    clinica.cadastrar_tutor(
        "Julya Altheman de Camargo",
        "33333333333",
        "19999990003"
    )

    clinica.cadastrar_animal(
        "33333333333",
        "Nina",
        "Canina",
        "SRD",
        1
    )

    # PRODUTOS

    produtos = (
        (
            "MED001",
            "Antibiótico veterinário",
            CategoriaProduto.MEDICAMENTO,
            10
        ),
        (
            "MED002",
            "Vermífugo",
            CategoriaProduto.MEDICAMENTO,
            5
        ),
        (
            "MED003",
            "Analgésico veterinário",
            CategoriaProduto.MEDICAMENTO,
            5
        ),
        (
            "VAC001",
            "Vacina antirrábica",
            CategoriaProduto.VACINA,
            10
        ),
        (
            "VAC002",
            "Vacina múltipla",
            CategoriaProduto.VACINA,
            5
        ),
        (
            "MAT001",
            "Atadura",
            CategoriaProduto.MATERIAL,
            10
        ),
        (
            "MAT002",
            "Gaze estéril",
            CategoriaProduto.MATERIAL,
            20
        )
    )

    for codigo, nome, categoria, minimo in produtos:
        clinica.estoque.cadastrar_produto(
            codigo, nome, categoria, minimo
        )

    # LOTES

    lotes = (
        ("MED001", 8, 15, 30, 120, 10),
        ("MED001", 10, 17, 15, 180, 20),
        ("MED002", 12, 25, 20, 120, 15),
        ("MED003", 10, 20, 10, 90, 3),
        ("VAC001", 30, 65, 15, 120, 20),
        ("VAC002", 40, 85, 10, 120, 4),
        ("MAT001", 3, 8, 30, None, 30),
        ("MAT002", 2, 5, 15, None, 50)
    )

    for (
        codigo,
        compra,
        venda,
        dias_compra,
        dias_validade,
        quantidade
    ) in lotes:

        validade = None

        if dias_validade is not None:
            validade = hoje + timedelta(
                days=dias_validade
            )

        clinica.estoque.adicionar_lote(
            codigo,
            "Distribuidora Veterinária",
            compra,
            venda,
            hoje - timedelta(days=dias_compra),
            validade,
            quantidade
        )

    # FILA DE ATENDIMENTO

    clinica.registrar_chegada(
        "11111111111",
        "Bella",
        "Consulta de rotina"
    )

    clinica.registrar_chegada(
        "22222222222",
        "Agnes",
        "Ferimento na orelha"
    )

    clinica.registrar_chegada(
        "33333333333",
        "Nina",
        "Dificuldade respiratória",
        emergencia=True
    )

    clinica.registrar_chegada(
        "11111111111",
        "Lili",
        "Avaliação geriátrica"
    )
