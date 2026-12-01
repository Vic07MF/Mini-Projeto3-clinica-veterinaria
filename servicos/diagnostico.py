
from estruturas.lista_encadeada import ListaEncadeada

from modelos.anatomia import criar_arvore_anatomica
from modelos.diagnostico import (
    EstadoSaude,
    ParametrosClinicos
)
from modelos.exame import (
    ExameComplementar,
    TipoExame,
    EstadoExame
)


class ServicoDiagnostico:
    """Gerencia o diagnóstico clínico de um atendimento."""

    def __init__(self):
        self._arvore = criar_arvore_anatomica()
        self._exames = ListaEncadeada()
        self._proximo_numero_exame = 1

        self.parametros = ParametrosClinicos()
        self.observacoes = ""

    # EXAME FÍSICO

    def buscar_estrutura(self, identificador):
        identificador = identificador.strip().casefold()

        if not identificador:
            return None

        return self._arvore.buscar(
            lambda dado:
            dado.nome.casefold() == identificador
            or (
                dado.codigo is not None
                and dado.codigo.casefold() == identificador
            )
        )

    def avaliar_estrutura(
        self, identificador, estado, observacao=None
    ):
        if not isinstance(estado, EstadoSaude):
            raise ValueError("Estado de saúde inválido.")

        no = self.buscar_estrutura(identificador)

        if no is None:
            raise ValueError(
                "Estrutura anatômica não encontrada."
            )

        no.dado.estado = estado

        if observacao is not None:
            no.dado.registrar_observacao(observacao)

        return no.dado

    def marcar_alterado(
        self, identificador, observacao=None
    ):
        return self.avaliar_estrutura(
            identificador,
            EstadoSaude.ALTERADO,
            observacao
        )

    def marcar_saudavel(self, identificador):
        return self.avaliar_estrutura(
            identificador,
            EstadoSaude.SAUDAVEL
        )

    def marcar_nao_avaliado(self, identificador):
        return self.avaliar_estrutura(
            identificador,
            EstadoSaude.NAO_AVALIADO
        )

    def percorrer(self):
        yield from self._arvore.pre_ordem()

    def exibir_arvore(self):
        return "\n".join(
            f"{'    ' * nivel}{no.dado}"
            for no, nivel in self.percorrer()
        )

    def listar_alteracoes(self):
        for no, nivel in self.percorrer():
            if no.dado.esta_alterado():
                yield no.dado

    def total_alteracoes(self):
        return sum(
            1 for estrutura in self.listar_alteracoes()
        )

    def total_estruturas(self):
        return sum(
            1 for no, nivel in self.percorrer()
        )

    def total_folhas(self):
        return sum(
            1
            for no, nivel in self.percorrer()
            if no.eh_folha()
        )

    def possui_alteracoes(self):
        for estrutura in self.listar_alteracoes():
            return True

        return False

    def resumo_avaliacao(self):
        saudaveis = 0
        alterados = 0
        nao_avaliados = 0

        for no, nivel in self.percorrer():
            if not no.eh_folha():
                continue

            estado = no.dado.estado

            if estado == EstadoSaude.SAUDAVEL:
                saudaveis += 1

            elif estado == EstadoSaude.ALTERADO:
                alterados += 1

            else:
                nao_avaliados += 1

        return saudaveis, alterados, nao_avaliados

    def limpar_diagnostico(self):
        for no, nivel in self.percorrer():
            no.dado.marcar_nao_avaliado()
            no.dado.registrar_observacao("")

    # PARÂMETROS E OBSERVAÇÕES

    def registrar_parametros(
        self,
        peso=None,
        temperatura=None,
        frequencia_cardiaca=None,
        frequencia_respiratoria=None,
        preenchimento_capilar=None
    ):
        self.parametros.atualizar(
            peso,
            temperatura,
            frequencia_cardiaca,
            frequencia_respiratoria,
            preenchimento_capilar
        )

    def registrar_observacoes(self, observacoes):
        self.observacoes = observacoes.strip()

    # EXAMES COMPLEMENTARES

    def solicitar_exame(
        self, nome, tipo, justificativa=""
    ):
        nome = nome.strip()

        if not nome:
            raise ValueError(
                "Informe o nome do exame."
            )

        if not isinstance(tipo, TipoExame):
            raise ValueError("Tipo de exame inválido.")

        exame = ExameComplementar(
            self._proximo_numero_exame,
            nome,
            tipo,
            justificativa.strip()
        )

        self._exames.inserir(exame)
        self._proximo_numero_exame += 1

        return exame

    def buscar_exame(self, numero):
        return self._exames.buscar(
            lambda exame: exame.numero == numero
        )

    def registrar_resultado_exame(
        self, numero, resultado
    ):
        exame = self.buscar_exame(numero)

        if exame is None:
            raise ValueError("Exame não encontrado.")

        exame.registrar_resultado(resultado)

        return exame

    def cancelar_exame(self, numero):
        exame = self.buscar_exame(numero)

        if exame is None:
            raise ValueError("Exame não encontrado.")

        exame.cancelar()

        return exame

    def listar_exames(self):
        yield from self._exames

    def listar_exames_pendentes(self):
        for exame in self._exames:
            if exame.estado == EstadoExame.SOLICITADO:
                yield exame

    def necessita_exames(self):
        for exame in self._exames:
            if exame.estado == EstadoExame.SOLICITADO:
                return True

        return False

    def total_exames(self):
        return len(self._exames)

    def total_exames_pendentes(self):
        return sum(
            1 for exame in self.listar_exames_pendentes()
        )
