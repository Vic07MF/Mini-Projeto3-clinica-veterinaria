
import unittest

from modelos.diagnostico import EstadoSaude
from modelos.exame import TipoExame, EstadoExame
from modelos.cadastro import Animal, Tutor
from modelos.atendimento import Atendimento
from servicos.diagnostico import ServicoDiagnostico


class TestDiagnostico(unittest.TestCase):

    def setUp(self):
        self.d = ServicoDiagnostico()

    def test_total_nos(self):
        self.assertEqual(
            self.d.total_estruturas(), 41
        )

    def test_total_folhas(self):
        self.assertEqual(self.d.total_folhas(), 31)

    def test_total_categorias(self):
        raiz = self.d.buscar_estrutura("Animal")

        self.assertEqual(
            len(list(raiz.filhos())), 9
        )

    def test_estado_inicial(self):
        for no, nivel in self.d.percorrer():
            self.assertEqual(
                no.dado.estado,
                EstadoSaude.NAO_AVALIADO
            )

    def test_codigos_unicos(self):
        codigos = [
            no.dado.codigo
            for no, nivel in self.d.percorrer()
            if no.eh_folha()
        ]

        self.assertEqual(
            len(codigos), len(set(codigos))
        )

    def test_codigos_apenas_nas_folhas(self):
        for no, nivel in self.d.percorrer():
            if no.eh_folha():
                self.assertIsNotNone(no.dado.codigo)
            else:
                self.assertIsNone(no.dado.codigo)

    def test_buscar_por_codigo(self):
        no = self.d.buscar_estrutura("CAB01")
        self.assertEqual(no.dado.nome, "Olhos")

    def test_buscar_por_nome(self):
        no = self.d.buscar_estrutura("olhos")
        self.assertEqual(no.dado.codigo, "CAB01")

    def test_buscar_inexistente(self):
        self.assertIsNone(
            self.d.buscar_estrutura("XYZ99")
        )

    def test_marcar_alterado(self):
        estrutura = self.d.marcar_alterado(
            "ABD01", "Sensibilidade abdominal."
        )

        self.assertTrue(estrutura.esta_alterado())

        self.assertEqual(
            estrutura.observacao,
            "Sensibilidade abdominal."
        )

    def test_marcar_saudavel(self):
        estrutura = self.d.marcar_saudavel("CAB01")

        self.assertEqual(
            estrutura.estado,
            EstadoSaude.SAUDAVEL
        )

    def test_marcar_nao_avaliado(self):
        self.d.marcar_saudavel("CAB01")

        estrutura = self.d.marcar_nao_avaliado(
            "CAB01"
        )

        self.assertEqual(
            estrutura.estado,
            EstadoSaude.NAO_AVALIADO
        )

    def test_alterar_categoria(self):
        estrutura = self.d.marcar_alterado(
            "Sistema respiratório"
        )

        self.assertTrue(estrutura.esta_alterado())

    def test_estrutura_inexistente(self):
        with self.assertRaises(ValueError):
            self.d.marcar_alterado("XYZ99")

    def test_resumo_avaliacao(self):
        self.d.marcar_saudavel("CAB01")
        self.d.marcar_alterado("ABD01")

        self.assertEqual(
            self.d.resumo_avaliacao(),
            (1, 1, 29)
        )

    def test_listar_alteracoes(self):
        self.d.marcar_alterado("CAB01")
        self.d.marcar_alterado("ABD01")

        codigos = [
            item.codigo
            for item in self.d.listar_alteracoes()
        ]

        self.assertEqual(
            codigos, ["CAB01", "ABD01"]
        )

    def test_exibicao_indentada(self):
        texto = self.d.exibir_arvore()

        self.assertIn(
            "    Cabeça - Não avaliado",
            texto
        )

        self.assertIn(
            "        Olhos [CAB01] - Não avaliado",
            texto
        )

    def test_limpar_diagnostico(self):
        self.d.marcar_alterado(
            "CAB01", "Vermelhidão."
        )

        self.d.limpar_diagnostico()

        self.assertEqual(
            self.d.resumo_avaliacao(),
            (0, 0, 31)
        )

        no = self.d.buscar_estrutura("CAB01")

        self.assertEqual(no.dado.observacao, "")

    def test_parametros_clinicos(self):
        self.d.registrar_parametros(
            peso=12.5,
            temperatura=38.7
        )

        self.assertEqual(
            self.d.parametros.peso, 12.5
        )

        self.assertEqual(
            self.d.parametros.temperatura, 38.7
        )

    def test_parametro_invalido(self):
        with self.assertRaises(ValueError):
            self.d.registrar_parametros(peso=-5)

    def test_observacoes_gerais(self):
        self.d.registrar_observacoes(
            "Paciente com falta de apetite."
        )

        self.assertEqual(
            self.d.observacoes,
            "Paciente com falta de apetite."
        )

    def test_solicitar_exame(self):
        exame = self.d.solicitar_exame(
            "Hemograma",
            TipoExame.LABORATORIAL
        )

        self.assertEqual(
            exame.estado,
            EstadoExame.SOLICITADO
        )

        self.assertEqual(self.d.total_exames(), 1)

    def test_multiplos_exames(self):
        primeiro = self.d.solicitar_exame(
            "Hemograma",
            TipoExame.LABORATORIAL
        )

        segundo = self.d.solicitar_exame(
            "Radiografia",
            TipoExame.IMAGEM
        )

        self.assertNotEqual(
            primeiro.numero, segundo.numero
        )

        self.assertEqual(self.d.total_exames(), 2)

    def test_buscar_exame(self):
        exame = self.d.solicitar_exame(
            "Hemograma",
            TipoExame.LABORATORIAL
        )

        self.assertIs(
            self.d.buscar_exame(exame.numero),
            exame
        )

    def test_registrar_resultado(self):
        exame = self.d.solicitar_exame(
            "Hemograma",
            TipoExame.LABORATORIAL
        )

        self.d.registrar_resultado_exame(
            exame.numero,
            "Resultado registrado."
        )

        self.assertEqual(
            exame.estado,
            EstadoExame.REALIZADO
        )

        self.assertEqual(
            self.d.total_exames_pendentes(), 0
        )

    def test_cancelar_exame(self):
        exame = self.d.solicitar_exame(
            "Radiografia",
            TipoExame.IMAGEM
        )

        self.d.cancelar_exame(exame.numero)

        self.assertEqual(
            exame.estado,
            EstadoExame.CANCELADO
        )

        self.assertEqual(self.d.total_exames(), 1)

        self.assertFalse(self.d.necessita_exames())

    def test_necessita_exames(self):
        self.assertFalse(self.d.necessita_exames())

        self.d.solicitar_exame(
            "Hemograma",
            TipoExame.LABORATORIAL
        )

        self.assertTrue(self.d.necessita_exames())

    def test_exame_sem_nome(self):
        with self.assertRaises(ValueError):
            self.d.solicitar_exame(
                "",
                TipoExame.LABORATORIAL
            )

    def test_exame_inexistente(self):
        with self.assertRaises(ValueError):
            self.d.cancelar_exame(999)

    def test_diagnosticos_independentes(self):
        tutor = Tutor(
            "Mariana",
            "12345678901",
            "19999999999"
        )

        animal = Animal(
            "Bella", "Canina", "SRD", 6
        )

        primeiro = Atendimento(
            animal, tutor, "Vômito"
        )

        segundo = Atendimento(
            animal, tutor, "Retorno"
        )

        primeiro.diagnostico.marcar_alterado("ABD01")

        primeiro.diagnostico.solicitar_exame(
            "Hemograma",
            TipoExame.LABORATORIAL
        )

        self.assertFalse(
            segundo.diagnostico.possui_alteracoes()
        )

        self.assertEqual(
            segundo.diagnostico.total_exames(), 0
        )


if __name__ == "__main__":
    unittest.main()
