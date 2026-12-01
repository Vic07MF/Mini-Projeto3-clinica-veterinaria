
from estruturas.no import No


class Fila:
    """Fila encadeada que segue o princípio FIFO."""

    def __init__(self):
        self._inicio = None
        self._fim = None
        self._tamanho = 0

    def enfileirar(self, dado):
        novo = No(dado)

        if self.esta_vazia():
            self._inicio = novo
        else:
            self._fim.proximo = novo

        self._fim = novo
        self._tamanho += 1

    def desenfileirar(self):
        if self.esta_vazia():
            return None

        removido = self._inicio
        self._inicio = removido.proximo
        self._tamanho -= 1

        if self.esta_vazia():
            self._fim = None

        return removido.dado

    def consultar(self):
        if self.esta_vazia():
            return None

        return self._inicio.dado

    def esta_vazia(self):
        return self._tamanho == 0

    def __len__(self):
        return self._tamanho

    def __iter__(self):
        atual = self._inicio

        while atual is not None:
            yield atual.dado
            atual = atual.proximo
