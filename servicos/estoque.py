
from datetime import date
from decimal import Decimal, InvalidOperation

from estruturas.lista_encadeada import ListaEncadeada
from estruturas.fila import Fila

from modelos.estoque import (
    Produto,
    Lote,
    CategoriaProduto,
    RegistroPerda,
    RegistroConsumo,
    RegistroAjuste
)


class ServicoEstoque:
    """Gerencia produtos, lotes e movimentações."""

    def __init__(self):
        self._produtos = ListaEncadeada()
        self._perdas = ListaEncadeada()
        self._consumos = ListaEncadeada()
        self._ajustes = ListaEncadeada()

        self._proximo_lote = 1

    # VALIDAÇÕES

    @staticmethod
    def _validar_quantidade(quantidade, minimo=1):
        if (
            type(quantidade) is not int
            or quantidade < minimo
        ):
            raise ValueError("Quantidade inválida.")

    @staticmethod
    def _validar_preco(valor):
        try:
            preco = Decimal(str(valor))
        except (InvalidOperation, ValueError):
            raise ValueError("Preço inválido.")

        if not preco.is_finite() or preco < 0:
            raise ValueError("Preço inválido.")

        return preco.quantize(Decimal("0.01"))

    # PRODUTOS

    def cadastrar_produto(
        self,
        codigo,
        nome,
        categoria,
        estoque_minimo=5
    ):
        codigo = codigo.strip().upper()
        nome = nome.strip()

        if not codigo or not nome:
            raise ValueError(
                "Informe o código e o nome do produto."
            )

        if not isinstance(categoria, CategoriaProduto):
            raise ValueError("Categoria inválida.")

        self._validar_quantidade(estoque_minimo, 0)

        if self.buscar_produto(codigo) is not None:
            raise ValueError("Produto já cadastrado.")

        produto = Produto(
            codigo,
            nome,
            categoria,
            estoque_minimo
        )

        self._produtos.inserir(produto)

        return produto

    def buscar_produto(self, codigo):
        codigo = codigo.strip().upper()

        return self._produtos.buscar(
            lambda produto: produto.codigo == codigo
        )

    def _obter_produto(self, codigo):
        produto = self.buscar_produto(codigo)

        if produto is None:
            raise ValueError("Produto não encontrado.")

        return produto

    def listar_produtos(self):
        yield from self._produtos

    def atualizar_estoque_minimo(self, codigo, minimo):
        self._validar_quantidade(minimo, 0)

        produto = self._obter_produto(codigo)
        produto.estoque_minimo = minimo

        return produto

    # LOTES

    def adicionar_lote(
        self,
        codigo_produto,
        fornecedor,
        preco_compra,
        preco_venda,
        data_compra,
        data_validade,
        quantidade
    ):
        produto = self._obter_produto(codigo_produto)

        fornecedor = fornecedor.strip()

        if not fornecedor:
            raise ValueError("Informe o fornecedor.")

        self._validar_quantidade(quantidade)

        preco_compra = self._validar_preco(preco_compra)
        preco_venda = self._validar_preco(preco_venda)

        if type(data_compra) is not date:
            raise ValueError("Data de compra inválida.")

        if data_compra > date.today():
            raise ValueError(
                "A compra não pode ter data futura."
            )

        if data_validade is not None:
            if type(data_validade) is not date:
                raise ValueError(
                    "Data de validade inválida."
                )

            if data_validade < data_compra:
                raise ValueError(
                    "A validade não pode anteceder a compra."
                )

        elif produto.categoria in (
            CategoriaProduto.MEDICAMENTO,
            CategoriaProduto.VACINA
        ):
            raise ValueError(
                "Medicamentos e vacinas exigem validade."
            )

        codigo_lote = f"LOT{self._proximo_lote:04d}"

        lote = Lote(
            codigo_lote,
            fornecedor,
            preco_compra,
            preco_venda,
            data_compra,
            data_validade,
            quantidade
        )

        self._inserir_lote_ordenado(produto, lote)

        self._proximo_lote += 1

        return lote

    def _inserir_lote_ordenado(self, produto, novo):
        """Mantém os lotes em ordem de data de compra."""

        nova_fila = Fila()
        inserido = False

        while not produto.lotes.esta_vazia():
            atual = produto.lotes.desenfileirar()

            if (
                not inserido
                and novo.data_compra < atual.data_compra
            ):
                nova_fila.enfileirar(novo)
                inserido = True

            nova_fila.enfileirar(atual)

        if not inserido:
            nova_fila.enfileirar(novo)

        produto.lotes = nova_fila

    def buscar_lote(self, codigo_produto, codigo_lote):
        produto = self._obter_produto(codigo_produto)

        codigo_lote = codigo_lote.strip().upper()

        for lote in produto.lotes:
            if lote.codigo == codigo_lote:
                return lote

        return None

    def listar_lotes(self, codigo_produto):
        produto = self._obter_produto(codigo_produto)

        yield from produto.lotes

    # VALIDADE E PERDAS

    def _descartar_vencidos_produto(
        self, produto, referencia
    ):
        nova_fila = Fila()
        descartados = 0

        while not produto.lotes.esta_vazia():
            lote = produto.lotes.desenfileirar()

            if lote.esta_vencido(referencia):
                perda = RegistroPerda(
                    produto,
                    lote,
                    lote.quantidade,
                    "Validade vencida"
                )

                self._perdas.inserir(perda)
                descartados += lote.quantidade

            else:
                nova_fila.enfileirar(lote)

        produto.lotes = nova_fila

        return descartados

    def descartar_vencidos(self, referencia=None):
        if referencia is None:
            referencia = date.today()

        total = 0

        for produto in self._produtos:
            total += self._descartar_vencidos_produto(
                produto, referencia
            )

        return total

    def listar_perdas(self):
        yield from self._perdas

    def valor_total_perdas(self):
        return sum(
            (
                perda.valor_perda
                for perda in self._perdas
            ),
            Decimal("0.00")
        )

    # CONSUMO FIFO

    def consultar_disponibilidade(
        self, codigo_produto, quantidade
    ):
        self._validar_quantidade(quantidade)

        produto = self._obter_produto(codigo_produto)

        return (
            produto.quantidade_disponivel()
            >= quantidade
        )

    def calcular_valor_consumo(
        self, codigo_produto, quantidade
    ):
        """Simula o valor sem retirar unidades."""

        self._validar_quantidade(quantidade)

        produto = self._obter_produto(codigo_produto)

        if produto.quantidade_disponivel() < quantidade:
            raise ValueError("Estoque insuficiente.")

        restante = quantidade
        total = Decimal("0.00")

        for lote in produto.lotes:
            if lote.esta_vencido():
                continue

            retirar = min(restante, lote.quantidade)

            total += retirar * lote.preco_venda
            restante -= retirar

            if restante == 0:
                break

        return total

    def consumir_produto(
        self, codigo_produto, quantidade
    ):
        self._validar_quantidade(quantidade)

        produto = self._obter_produto(codigo_produto)

        referencia = date.today()

        if (
            produto.quantidade_disponivel(referencia)
            < quantidade
        ):
            raise ValueError("Estoque insuficiente.")

        self._descartar_vencidos_produto(
            produto, referencia
        )

        restante = quantidade
        registros = ListaEncadeada()

        while restante > 0:
            lote = produto.lotes.consultar()

            retirar = min(restante, lote.quantidade)

            registro = RegistroConsumo(
                produto,
                lote,
                retirar
            )

            lote.quantidade -= retirar
            restante -= retirar

            registros.inserir(registro)
            self._consumos.inserir(registro)

            if lote.quantidade == 0:
                produto.lotes.desenfileirar()

        return registros

    def listar_consumos(self):
        yield from self._consumos

    # AJUSTE DE INVENTÁRIO

    def ajustar_inventario(
        self,
        codigo_produto,
        codigo_lote,
        nova_quantidade,
        motivo
    ):
        self._validar_quantidade(nova_quantidade, 0)

        motivo = motivo.strip()

        if not motivo:
            raise ValueError(
                "Informe o motivo do ajuste."
            )

        produto = self._obter_produto(codigo_produto)

        lote = self.buscar_lote(
            codigo_produto, codigo_lote
        )

        if lote is None:
            raise ValueError("Lote não encontrado.")

        if lote.esta_vencido():
            raise ValueError(
                "Lotes vencidos devem ser descartados."
            )

        anterior = lote.quantidade

        ajuste = RegistroAjuste(
            produto,
            lote,
            anterior,
            nova_quantidade,
            motivo
        )

        if nova_quantidade < anterior:
            perda = RegistroPerda(
                produto,
                lote,
                anterior - nova_quantidade,
                motivo
            )

            self._perdas.inserir(perda)

        lote.quantidade = nova_quantidade

        self._ajustes.inserir(ajuste)

        if nova_quantidade == 0:
            self._remover_lote_vazio(produto, lote)

        return ajuste

    def _remover_lote_vazio(self, produto, alvo):
        nova_fila = Fila()

        while not produto.lotes.esta_vazia():
            lote = produto.lotes.desenfileirar()

            if lote is not alvo:
                nova_fila.enfileirar(lote)

        produto.lotes = nova_fila

    def listar_ajustes(self):
        yield from self._ajustes

    # INDICADORES

    def listar_alertas(self):
        for produto in self._produtos:
            if produto.estoque_baixo():
                yield produto

    def total_alertas(self):
        return sum(
            1 for produto in self.listar_alertas()
        )

    def total_produtos(self):
        return len(self._produtos)

    def total_unidades(self):
        return sum(
            produto.quantidade_disponivel()
            for produto in self._produtos
        )

    def valor_total_estoque(self):
        return sum(
            (
                produto.valor_em_estoque()
                for produto in self._produtos
            ),
            Decimal("0.00")
        )
