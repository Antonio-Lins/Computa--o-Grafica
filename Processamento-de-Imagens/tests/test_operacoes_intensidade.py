import unittest

from pdi.histograma import calcular_histograma, equalizar_histograma
from pdi.intensidade import faixa_dinamica, gamma, negativo, sigmoide
from pdi.modelo import ImagemCinza
from pdi.operacoes import OPERACOES, operar


class TestOperacoes(unittest.TestCase):
    def setUp(self):
        self.a = ImagemCinza(2, 1, [64, 200])
        self.b = ImagemCinza(2, 1, [128, 50])

    def test_sete_operacoes_exigidas(self):
        self.assertEqual(
            set(OPERACOES),
            {"soma", "subtracao", "multiplicacao", "divisao", "or", "and", "xor"},
        )

    def test_multiplicacao_e_divisao_normalizadas(self):
        self.assertEqual(operar(self.a, self.b, "multiplicacao").dados, [32, 39])
        self.assertEqual(operar(self.a, self.b, "divisao").dados, [128, 255])

    def test_dimensoes_diferentes_nao_sao_cortadas_em_silencio(self):
        with self.assertRaises(ValueError):
            operar(self.a, ImagemCinza(1, 1, [20]), "soma")


class TestIntensidadeEHistograma(unittest.TestCase):
    def test_negativo(self):
        self.assertEqual(negativo(ImagemCinza(2, 1, [0, 255])).dados, [255, 0])

    def test_gamma_respeita_intervalo_do_enunciado(self):
        imagem = ImagemCinza(1, 1, [64])
        self.assertGreater(gamma(imagem, 0.5).dados[0], 64)
        with self.assertRaises(ValueError):
            gamma(imagem, 1.1)

    def test_sigmoide_tem_metade_da_saida_no_centro(self):
        resultado = sigmoide(ImagemCinza(1, 1, [127]), 127, 25)
        self.assertIn(resultado.dados[0], (127, 128))

    def test_faixa_dinamica_usa_w_target(self):
        resultado = faixa_dinamica(ImagemCinza(3, 1, [20, 40, 60]), 64)
        self.assertEqual(resultado.dados, [0, 32, 64])

    def test_equalizacao_e_dois_histogramas(self):
        imagem = ImagemCinza(4, 1, [0, 0, 100, 255])
        resultado = equalizar_histograma(imagem)
        self.assertEqual(sum(calcular_histograma(imagem)), 4)
        self.assertEqual(sum(calcular_histograma(resultado)), 4)
        self.assertEqual(resultado.dados[-1], 255)


if __name__ == "__main__":
    unittest.main()
