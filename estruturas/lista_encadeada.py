
from estruturas.no import No


class ListaEncadeada:
    """Lista simplesmente encadeada de tamanho dinâmico."""

    def __init__(self):
        self._inicio = None
        self._fim = None
        self._tamanho = 0

    def inserir(self, dado):
        novo = No(dado)

        if self.esta_vazia():
            self._inicio = novo
        else:
            self._fim.proximo = novo

        self._fim = novo
        self._tamanho += 1

    def buscar(self, criterio):
        atual = self._inicio

        while atual is not None:
            if criterio(atual.dado):
                return atual.dado

            atual = atual.proximo

        return None

    def remover(self, criterio):
        atual = self._inicio
        anterior = None

        while atual is not None:
            if criterio(atual.dado):

                if anterior is None:
                    self._inicio = atual.proximo
                else:
                    anterior.proximo = atual.proximo

                if atual is self._fim:
                    self._fim = anterior

                self._tamanho -= 1
                return atual.dado

            anterior = atual
            atual = atual.proximo

        return None

    def esta_vazia(self):
        return self._tamanho == 0

    def __len__(self):
        return self._tamanho

    def __iter__(self):
        atual = self._inicio

        while atual is not None:
            yield atual.dado
            atual = atual.proximo
