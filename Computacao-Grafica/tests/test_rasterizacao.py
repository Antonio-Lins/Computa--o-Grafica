import math
import unittest

from cg import circunferencias, conicas, elipse, retas


class TestRetas(unittest.TestCase):
    def test_dda_inclui_extremos_e_e_conexo(self):
        pontos = retas.dda(-2, 3, 5, -1)
        self.assertEqual(pontos[0], (-2, 3))
        self.assertEqual(pontos[-1], (5, -1))
        self.assertTrue(
            all(
                max(abs(b[0] - a[0]), abs(b[1] - a[1])) == 1
                for a, b in zip(pontos, pontos[1:])
            )
        )

    def test_ponto_medio_cobre_oito_octantes(self):
        destinos = [
            (7, 3),
            (3, 7),
            (-3, 7),
            (-7, 3),
            (-7, -3),
            (-3, -7),
            (3, -7),
            (7, -3),
        ]
        for destino in destinos:
            with self.subTest(destino=destino):
                pontos = retas.ponto_medio(0, 0, *destino)
                self.assertEqual(pontos[0], (0, 0))
                self.assertEqual(pontos[-1], destino)
                self.assertEqual(
                    len(pontos), max(abs(destino[0]), abs(destino[1])) + 1
                )

    def test_dda_cobre_oito_octantes(self):
        destinos = [
            (7, 3),
            (3, 7),
            (-3, 7),
            (-7, 3),
            (-7, -3),
            (-3, -7),
            (3, -7),
            (7, -3),
        ]
        for destino in destinos:
            with self.subTest(destino=destino):
                pontos = retas.dda(0, 0, *destino)
                self.assertEqual(pontos[0], (0, 0))
                self.assertEqual(pontos[-1], destino)
                self.assertEqual(
                    len(pontos), max(abs(destino[0]), abs(destino[1])) + 1
                )
                self.assertTrue(
                    all(
                        max(abs(b[0] - a[0]), abs(b[1] - a[1])) <= 1
                        for a, b in zip(pontos, pontos[1:])
                    )
                )
                self.assertTrue(
                    all(
                        max(abs(b[0] - a[0]), abs(b[1] - a[1])) == 1
                        for a, b in zip(pontos, pontos[1:])
                    )
                )

    def test_ponto_medio_e_reversivel(self):
        for inicio, fim in [((-5, 2), (4, -7)), ((0, 0), (1, 2))]:
            with self.subTest(inicio=inicio, fim=fim):
                ida = retas.ponto_medio(*inicio, *fim)
                volta = retas.ponto_medio(*fim, *inicio)
                self.assertEqual(ida, list(reversed(volta)))

    def test_ponto_medio_mantem_decisao_da_aula_no_empate(self):
        self.assertEqual(
            retas.ponto_medio(0, 0, 4, 2),
            [(0, 0), (1, 0), (2, 1), (3, 1), (4, 2)],
        )

    def test_segmento_de_um_ponto(self):
        self.assertEqual(retas.dda(2, 2, 2, 2), [(2, 2)])
        self.assertEqual(retas.ponto_medio(2, 2, 2, 2), [(2, 2)])


class TestCurvasRaster(unittest.TestCase):
    def test_tres_circunferencias_usam_simetria(self):
        for algoritmo in (
            circunferencias.equacao_explicita,
            circunferencias.trigonometrica,
            circunferencias.ponto_medio,
        ):
            with self.subTest(algoritmo=algoritmo.__name__):
                pontos = set(algoritmo(3, -2, 10))
                self.assertIn((13, -2), pontos)
                self.assertIn((-7, -2), pontos)
                self.assertIn((3, 8), pontos)
                self.assertIn((3, -12), pontos)
                for x, y in pontos:
                    espelho = (6 - x, -4 - y)
                    self.assertIn(espelho, pontos)

    def test_circunferencia_ponto_medio_aproxima_equacao(self):
        for x, y in circunferencias.ponto_medio(0, 0, 15):
            distancia = math.hypot(x, y)
            self.assertLessEqual(abs(distancia - 15), 0.75)

    def test_elipse_tem_extremos_e_simetria(self):
        pontos = set(elipse.ponto_medio(4, -3, 12, 7))
        for extremo in ((16, -3), (-8, -3), (4, 4), (4, -10)):
            self.assertIn(extremo, pontos)
        for x, y in pontos:
            self.assertIn((8 - x, -6 - y), pontos)

    def test_elipse_muito_excentrica_mantem_os_quatro_extremos(self):
        pontos = set(elipse.ponto_medio(0, 0, 10, 1))
        for extremo in ((10, 0), (-10, 0), (0, 1), (0, -1)):
            self.assertIn(extremo, pontos)

    def test_elipse_degenerada_vira_segmento(self):
        self.assertEqual(elipse.ponto_medio(0, 0, 0, 2), [(0, -2), (0, -1), (0, 0), (0, 1), (0, 2)])

    def test_secoes_conicas_abertas(self):
        self.assertIn((0, 0), conicas.parabola(0, 0, 2, 10))
        hiperbole = set(conicas.hiperbole(0, 0, 5, 3, 12))
        self.assertIn((5, 0), hiperbole)
        self.assertIn((-5, 0), hiperbole)


if __name__ == "__main__":
    unittest.main()
