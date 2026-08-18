import os
import math
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

from cg.clipping import cohen_sutherland
from cg.ui import (
    Aplicacao,
    CENTRO_CUBO,
    CENTRO_OBJETO_2D,
    COMPRIMENTO_LINHA_COHEN,
    JANELA_COHEN,
)


class TestApresentacaoCompleta(unittest.TestCase):
    def setUp(self):
        self.app = Aplicacao()

    def tearDown(self):
        pygame.quit()

    @staticmethod
    def _clique(posicao):
        return pygame.event.Event(
            pygame.MOUSEBUTTONDOWN,
            {"button": 1, "pos": posicao},
        )

    def test_percorre_todas_as_telas_e_controles(self):
        app = self.app
        app._desenhar()

        campos_item1 = [4, 4, 3, 3, 3, 4, 4, 5]
        app.item = 1
        for primitiva, quantidade in enumerate(campos_item1):
            app.primitiva = primitiva
            app._desenhar()
            self.assertEqual(len(app.campos_parametros), quantidade)

        # Edita um valor como o usuário faria durante a apresentação.
        campo = app.campos_parametros[0][0]
        app._processar_mouse_parametros(self._clique(campo.center))
        app._processar_tecla(pygame.K_BACKSPACE)
        app._processar_tecla(pygame.K_1, "1")
        app._processar_tecla(pygame.K_RETURN)
        self.assertEqual(app.parametros_item1[7][0], 1.0)

        app.item = 2
        for modo in range(3):
            app.modo_recorte = modo
            app._desenhar()

        app.item = 3
        app.modo_3d = False
        for operacao in range(5):
            app.selecao_operacao = operacao
            app._desenhar()
            app._processar_tecla(pygame.K_RETURN)
        self.assertEqual(len(app.operacoes_2d), 5)

        # Rotação, escala, cisalhamento e reflexão usam o centro atual.
        for operacao_local in range(1, 5):
            app.operacoes_2d.clear()
            app.selecao_operacao = 0
            app.parametros_2d[0] = [25.0, -10.0]
            app._adicionar_transformacao()
            centro_transladado = app._centro_atual_2d()
            app.selecao_operacao = operacao_local
            app._adicionar_transformacao()
            for obtido, esperado in zip(app._centro_atual_2d(), centro_transladado):
                self.assertAlmostEqual(obtido, esperado)
            self.assertNotEqual(centro_transladado, CENTRO_OBJETO_2D)

        app.selecao_operacao = 4
        referencias = []
        for _ in range(4):
            referencias.append(app._opcoes_2d()[-1])
            app._processar_tecla(pygame.K_UP)
        self.assertEqual(
            referencias,
            ["Reflexão X", "Reflexão Y", "Reflexão origem", "Reflexão y=x"],
        )

        app._processar_tecla(pygame.K_TAB)
        self.assertTrue(app.modo_3d)
        for operacao in range(7):
            app.selecao_operacao = operacao
            app._desenhar()
            if operacao == 5:
                self.assertEqual(len(app.campos_parametros), 6)
            app._processar_tecla(pygame.K_RETURN)
        self.assertEqual(len(app.operacoes_3d), 7)

        for operacao_local in range(1, 7):
            app.operacoes_3d.clear()
            app.selecao_operacao = 0
            app.parametros_3d[0] = [10.0, -5.0, 7.0]
            app._adicionar_transformacao()
            centro_3d_transladado = app._centro_atual_3d()
            app.selecao_operacao = operacao_local
            app._adicionar_transformacao()
            for obtido, esperado in zip(app._centro_atual_3d(), centro_3d_transladado):
                self.assertAlmostEqual(obtido, esperado)
            self.assertNotEqual(centro_3d_transladado, CENTRO_CUBO)

        app.selecao_operacao = 6
        planos = []
        for _ in range(3):
            planos.append(app._opcoes_3d()[-1])
            app._processar_tecla(pygame.K_UP)
        self.assertEqual(planos, ["Reflexão XY", "Reflexão YZ", "Reflexão XZ"])

        app.item = 4
        self.assertEqual(
            [nome for nome, _ in app.imagens],
            ["Airplane.pgm", "lena.pgm", "Lenag.pgm", "Lenasalp.pgm"],
        )
        campos_item4 = [0, 2, 2, 0, 2, 1]
        for operacao, quantidade in enumerate(campos_item4):
            app.operacao_imagem = operacao
            app._desenhar()
            self.assertEqual(len(app.campos_parametros), quantidade)
            if operacao == 3:
                self.assertEqual(len(app.botoes_reflexao_imagem), 2)
                vertical = app.botoes_reflexao_imagem[1][0]
                app._processar_mouse_parametros(self._clique(vertical.center))
                self.assertEqual(app.parametros_imagem[3][0], 1.0)
        self.assertEqual(len(app.botoes_imagens), 2)
        proxima = app.botoes_imagens[1][0]
        app._processar_mouse_parametros(self._clique(proxima.center))
        self.assertEqual(app.indice_imagem, 1)
        self.assertEqual(app.imagens[app.indice_imagem][0], "lena.pgm")

        app.item = 5
        app._desenhar()
        botao_p1 = app.botoes_bezier[1][0]
        app._processar_mouse(self._clique(botao_p1.center))
        self.assertEqual(app.ponto_bezier_selecionado, 1)
        self.assertEqual(len(app.campos_parametros), 2)

    def test_exemplo_visual_do_cohen_em_janela_200_por_200(self):
        app = self.app
        app.item = 2
        app.modo_recorte = 0
        app.angulo_linha = 35.0
        app._desenhar()

        centro = (100.0, 100.0)
        angulo = -math.radians(app.angulo_linha)
        deslocamento = (
            math.cos(angulo) * COMPRIMENTO_LINHA_COHEN / 2,
            math.sin(angulo) * COMPRIMENTO_LINHA_COHEN / 2,
        )
        recortado = cohen_sutherland(
            (centro[0] - deslocamento[0], centro[1] - deslocamento[1]),
            (centro[0] + deslocamento[0], centro[1] + deslocamento[1]),
            JANELA_COHEN,
        )
        self.assertIsNotNone(recortado)
        assert recortado is not None
        self.assertAlmostEqual(recortado[0][0], 0.0)
        self.assertAlmostEqual(recortado[0][1], 170.02, places=2)
        self.assertAlmostEqual(recortado[1][0], 200.0)
        self.assertAlmostEqual(recortado[1][1], 29.98, places=2)


if __name__ == "__main__":
    unittest.main()
