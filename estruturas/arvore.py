
from estruturas.lista_encadeada import ListaEncadeada


class NoArvore:
    """Nó de uma árvore com quantidade dinâmica de filhos."""

    def __init__(self, dado):
        self.dado = dado
        self._filhos = ListaEncadeada()

    def adicionar_filho(self, dado):
        filho = NoArvore(dado)
        self._filhos.inserir(filho)

        return filho

    def filhos(self):
        yield from self._filhos

    def eh_folha(self):
        return self._filhos.esta_vazia()


class ArvoreNAria:
    """Árvore genérica com percurso em profundidade."""

    def __init__(self, dado_raiz):
        self._raiz = NoArvore(dado_raiz)

    @property
    def raiz(self):
        return self._raiz

    def pre_ordem(self):
        yield from self._percorrer(self._raiz, 0)

    def _percorrer(self, no, nivel):
        yield no, nivel

        for filho in no.filhos():
            yield from self._percorrer(filho, nivel + 1)

    def buscar(self, criterio):
        for no, nivel in self.pre_ordem():
            if criterio(no.dado):
                return no

        return None
