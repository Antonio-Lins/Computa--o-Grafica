import unittest

from cg.clipping import (
    ABAIXO,
    ACIMA,
    DIREITA,
    ESQUERDA,
    codigo_regiao,
    cohen_sutherland,
    poligono_retangulo,
    sutherland_hodgman,
    weiler_atherton,
)
from cg.coordenadas import Retangulo


def area(poligono):
    return abs(
        sum(
            a[0] * b[1] - b[0] * a[1]
            for a, b in zip(poligono, poligono[1:] + poligono[:1])
        )
        / 2
    )


class TestCohenSutherland(unittest.TestCase):
    def setUp(self):
        self.janela = Retangulo(-2, -1, 3, 4)

    def test_convencao_dos_outcodes_da_aula(self):
        self.assertEqual(codigo_regiao((0, 5), self.janela), ACIMA)
        self.assertEqual(codigo_regiao((0, -2), self.janela), ABAIXO)
        self.assertEqual(codigo_regiao((4, 0), self.janela), DIREITA)
        self.assertEqual(codigo_regiao((-3, 0), self.janela), ESQUERDA)
        self.assertEqual(
            codigo_regiao((-3, 5), self.janela), ESQUERDA | ACIMA
        )

    def test_aceitacao_trivial(self):
        self.assertEqual(
            cohen_sutherland((0, 0), (2, 3), self.janela),
            ((0.0, 0.0), (2.0, 3.0)),
        )

    def test_rejeicao_trivial(self):
        self.assertIsNone(cohen_sutherland((-5, 5), (8, 5), self.janela))

    def test_recorte_horizontal_e_vertical(self):
        self.assertEqual(
            cohen_sutherland((-5, 2), (8, 2), self.janela),
            ((-2, 2.0), (3, 2.0)),
        )
        self.assertEqual(
            cohen_sutherland((1, -4), (1, 8), self.janela),
            ((1.0, -1), (1.0, 4)),
        )


class TestRecortePoligonos(unittest.TestCase):
    def test_sutherland_hodgman(self):
        sujeito = [(-2, 1), (2, 1), (2, 3), (-2, 3)]
        clip = poligono_retangulo(Retangulo(0, 0, 4, 2))
        resultado = sutherland_hodgman(sujeito, clip)
        self.assertAlmostEqual(area(resultado), 2.0)
        self.assertTrue(all(0 <= x <= 4 and 0 <= y <= 2 for x, y in resultado))

    def test_weiler_atherton_rotina_independente(self):
        sujeito = [(-2, 1), (2, 1), (2, 3), (-2, 3)]
        clip = poligono_retangulo(Retangulo(0, 0, 4, 2))
        resultados = weiler_atherton(sujeito, clip)
        self.assertEqual(len(resultados), 1)
        self.assertAlmostEqual(sum(area(p) for p in resultados), 2.0)

    def test_weiler_contem_poligono_sem_intersecoes(self):
        sujeito = [(1, 1), (2, 1), (2, 2), (1, 2)]
        clip = [(0, 0), (4, 0), (4, 4), (0, 4)]
        self.assertEqual(weiler_atherton(sujeito, clip), [sujeito])

    def test_weiler_pode_gerar_multiplos_poligonos(self):
        sujeito_em_c = [
            (0, 0),
            (6, 0),
            (6, 1),
            (2, 1),
            (2, 4),
            (6, 4),
            (6, 5),
            (0, 5),
        ]
        faixa = poligono_retangulo(Retangulo(4, -1, 8, 6))
        resultados = weiler_atherton(sujeito_em_c, faixa)
        self.assertEqual(len(resultados), 2)
        self.assertAlmostEqual(sum(area(p) for p in resultados), 4.0)

    def test_weiler_nao_cria_area_em_toque_de_aresta(self):
        sujeito = [(0, 0), (2, 0), (2, 2), (0, 2)]
        clip = [(2, 0), (4, 0), (4, 2), (2, 2)]
        self.assertEqual(weiler_atherton(sujeito, clip), [])

    def test_weiler_nao_cria_area_em_toque_de_vertice(self):
        sujeito = [(0, 0), (2, 0), (2, 2), (0, 2)]
        clip = [(2, 2), (4, 2), (4, 4), (2, 4)]
        self.assertEqual(weiler_atherton(sujeito, clip), [])

    def test_weiler_preserva_sobreposicao_com_area(self):
        sujeito = [(0, 0), (4, 0), (4, 4), (0, 4)]
        clip = [(2, 0), (6, 0), (6, 4), (2, 4)]
        resultados = weiler_atherton(sujeito, clip)
        self.assertEqual(len(resultados), 1)
        self.assertAlmostEqual(area(resultados[0]), 8.0)


if __name__ == "__main__":
    unittest.main()
