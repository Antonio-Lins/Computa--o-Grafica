import math
import unittest

from cg.coordenadas import Retangulo, mundo_para_ndc, mundo_para_viewport
from cg.matrizes import identidade
from cg.projecoes import isometrica
from cg.transformacoes2d import (
    aplicar_ponto as aplicar_2d,
    compor_transformacoes as compor_2d,
    escala_em_torno,
    reflexao as reflexao_2d,
    rotacao,
    translacao,
)
from cg.transformacoes3d import (
    aplicar_ponto as aplicar_3d,
    cisalhamento,
    compor_transformacoes as compor_3d,
    reflexao,
    rotacao_z,
    translacao as translacao_3d,
)
from cg.ui import Aplicacao


class TestCoordenadas(unittest.TestCase):
    def test_mundo_ndc_viewport(self):
        mundo = Retangulo(-10, -5, 10, 5)
        viewport = Retangulo(100, 50, 500, 250)
        self.assertEqual(mundo_para_ndc((0, 0), mundo), (0.5, 0.5))
        self.assertEqual(
            mundo_para_viewport((0, 0), mundo, viewport), (300.0, 150.0)
        )
        self.assertEqual(
            mundo_para_viewport((-10, -5), mundo, viewport, inverter_y=True),
            (100.0, 250.0),
        )


class TestTransformacoes2D(unittest.TestCase):
    def test_identidade(self):
        self.assertEqual(aplicar_2d(identidade(3), (2, -4)), (2.0, -4.0))

    def test_ordem_da_composicao(self):
        matriz = compor_2d([translacao(1, 0), rotacao(90)])
        x, y = aplicar_2d(matriz, (1, 0))
        self.assertAlmostEqual(x, 0.0, places=7)
        self.assertAlmostEqual(y, 2.0, places=7)

    def test_escala_com_ponto_fixo(self):
        matriz = escala_em_torno(2, 3, (4, -2))
        self.assertEqual(aplicar_2d(matriz, (4, -2)), (4.0, -2.0))

    def test_quatro_referencias_de_reflexao(self):
        ponto = (2, 3)
        self.assertEqual(aplicar_2d(reflexao_2d("x"), ponto), (2.0, -3.0))
        self.assertEqual(aplicar_2d(reflexao_2d("y"), ponto), (-2.0, 3.0))
        self.assertEqual(aplicar_2d(reflexao_2d("origem"), ponto), (-2.0, -3.0))
        self.assertEqual(aplicar_2d(reflexao_2d("y=x"), ponto), (3.0, 2.0))


class TestTransformacoes3D(unittest.TestCase):
    def test_matriz_4x4_e_ordem(self):
        matriz = compor_3d([translacao_3d(1, 0, 2), rotacao_z(90)])
        x, y, z = aplicar_3d(matriz, (1, 0, 0))
        self.assertAlmostEqual(x, 0.0, places=7)
        self.assertAlmostEqual(y, 2.0, places=7)
        self.assertAlmostEqual(z, 2.0, places=7)

    def test_projecao_isometrica_iguala_escalas_dos_eixos(self):
        origem = isometrica((0, 0, 0))
        eixos = [isometrica(p) for p in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]
        comprimentos = [math.dist(origem, eixo) for eixo in eixos]
        self.assertTrue(all(math.isclose(c, 1.0) for c in comprimentos))
        # Pontos na direção de visão (1,1,1) têm a mesma projeção.
        self.assertEqual(isometrica((1, 1, 1)), origem)

    def test_reflexao_nos_tres_planos(self):
        ponto = (2, 3, 4)
        self.assertEqual(aplicar_3d(reflexao("xy"), ponto), (2.0, 3.0, -4.0))
        self.assertEqual(aplicar_3d(reflexao("yz"), ponto), (-2.0, 3.0, 4.0))
        self.assertEqual(aplicar_3d(reflexao("xz"), ponto), (2.0, -3.0, 4.0))

    def test_cisalhamento_com_seis_coeficientes(self):
        matriz = cisalhamento(xy=2, xz=3, yx=4, yz=5, zx=6, zy=7)
        self.assertEqual(aplicar_3d(matriz, (1, 2, 3)), (14.0, 21.0, 23.0))

    def test_interface_percorre_xy_yz_xz(self):
        app = Aplicacao.__new__(Aplicacao)
        app.modo_3d = True
        app.selecao_operacao = 6
        app.parametros_3d = [[], [], [], [], [], [], [0.0]]

        planos = []
        for _ in range(3):
            planos.append(app._opcoes_3d()[-1])
            app._ajustar_parametro_transformacao(1)

        self.assertEqual(planos, ["Reflexão XY", "Reflexão YZ", "Reflexão XZ"])
        self.assertEqual(app._opcoes_3d()[-1], "Reflexão XY")

    def test_interface_expoe_cisalhamento_3d(self):
        app = Aplicacao.__new__(Aplicacao)
        app.parametros_3d = [[], [], [], [], [], [], [0.0]]
        self.assertEqual(len(app._opcoes_3d()), 7)
        self.assertEqual(app._opcoes_3d()[5], "Cisalhamento")


if __name__ == "__main__":
    unittest.main()
