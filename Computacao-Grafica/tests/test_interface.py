import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

from cg.ui import Aplicacao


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

        app.selecao_operacao = 6
        planos = []
        for _ in range(3):
            planos.append(app._opcoes_3d()[-1])
            app._processar_tecla(pygame.K_UP)
        self.assertEqual(planos, ["Reflexão XY", "Reflexão YZ", "Reflexão XZ"])

        app.item = 4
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

        app.item = 5
        app._desenhar()
        botao_p1 = app.botoes_bezier[1][0]
        app._processar_mouse(self._clique(botao_p1.center))
        self.assertEqual(app.ponto_bezier_selecionado, 1)
        self.assertEqual(len(app.campos_parametros), 2)


if __name__ == "__main__":
    unittest.main()
