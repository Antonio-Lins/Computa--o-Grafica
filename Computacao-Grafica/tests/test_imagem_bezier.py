import unittest
from pathlib import Path

from cg.bezier import curva_cubica, ponto_cubico
from cg.transformacoes_imagem import (
    matriz_cisalhamento,
    matriz_escala,
    matriz_reflexao_horizontal,
    matriz_reflexao_vertical,
    matriz_rotacao_centro,
    matriz_translacao,
    carregar_pbm,
    carregar_pgm,
    transformar,
)


class TestBezier(unittest.TestCase):
    def setUp(self):
        self.controle = [(1, 2), (3, 8), (7, -2), (9, 4)]

    def test_interpolacao_dos_extremos(self):
        self.assertEqual(ponto_cubico(self.controle, 0), self.controle[0])
        self.assertEqual(ponto_cubico(self.controle, 1), self.controle[3])

    def test_quantidade_de_amostras(self):
        curva = curva_cubica(self.controle, 20)
        self.assertEqual(len(curva), 21)
        self.assertEqual(curva[0], self.controle[0])
        self.assertEqual(curva[-1], self.controle[-1])


class TestTransformacoesImagem(unittest.TestCase):
    def setUp(self):
        self.imagem = [[1, 0, 0], [0, 1, 1]]

    def test_escala_altera_dimensoes_sem_cortar(self):
        resultado = transformar(self.imagem, matriz_escala(2, 3), 0)
        self.assertEqual((resultado.largura, resultado.altura), (6, 6))
        self.assertEqual(sum(map(sum, resultado.pixels)), 18)

    def test_translacao_preserva_pixels_e_registra_origem(self):
        resultado = transformar(self.imagem, matriz_translacao(5, -2), 0)
        self.assertEqual(resultado.pixels, self.imagem)
        self.assertEqual((resultado.origem_x, resultado.origem_y), (5, -2))

    def test_reflexao_horizontal(self):
        resultado = transformar(
            self.imagem, matriz_reflexao_horizontal(len(self.imagem[0])), 0
        )
        self.assertEqual(resultado.pixels, [[0, 0, 1], [1, 1, 0]])

    def test_reflexao_vertical(self):
        resultado = transformar(
            self.imagem, matriz_reflexao_vertical(len(self.imagem)), 0
        )
        self.assertEqual(resultado.pixels, [[0, 1, 1], [1, 0, 0]])

    def test_cisalhamento_preserva_pixels_acesos(self):
        resultado = transformar(self.imagem, matriz_cisalhamento(1, 0), 0)
        self.assertEqual(sum(map(sum, resultado.pixels)), 3)
        self.assertGreater(resultado.largura, len(self.imagem[0]))

    def test_rotacao_de_180_graus(self):
        resultado = transformar(
            self.imagem,
            matriz_rotacao_centro(180, len(self.imagem[0]), len(self.imagem)),
            0,
        )
        self.assertEqual(resultado.pixels, [[1, 1, 0], [0, 0, 1]])

    def test_carrega_imagem_binaria_pbm(self):
        caminho = Path(__file__).parent.parent / "assets" / "caractere_binario.pbm"
        imagem = carregar_pbm(caminho)
        self.assertEqual((len(imagem[0]), len(imagem)), (7, 9))
        self.assertTrue(all(pixel in (0, 1) for linha in imagem for pixel in linha))

    def test_carrega_as_quatro_imagens_pgm_fornecidas(self):
        pasta = Path(__file__).parent.parent / "images"
        dimensoes = {
            "Airplane.pgm": (256, 256),
            "lena.pgm": (256, 256),
            "Lenag.pgm": (243, 243),
            "Lenasalp.pgm": (243, 243),
        }
        for nome, dimensao in dimensoes.items():
            with self.subTest(nome=nome):
                imagem = carregar_pgm(pasta / nome)
                self.assertEqual((len(imagem[0]), len(imagem)), dimensao)
                self.assertTrue(
                    all(0 <= pixel <= 255 for linha in imagem for pixel in linha)
                )


if __name__ == "__main__":
    unittest.main()
