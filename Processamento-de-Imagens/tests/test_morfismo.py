import unittest

from pdi.modelo import ImagemCinza
from pdi.morfismo import (
    misturar,
    morfismo,
    pontos_padrao,
    redimensionar,
    reduzir_para_limite,
    transformacao_afim,
)


class TestMorfismo(unittest.TestCase):
    def setUp(self):
        self.a = ImagemCinza(4, 4, list(range(16)))
        self.b = ImagemCinza(4, 4, list(reversed(range(16))))
        self.pontos = pontos_padrao(4, 4)

    def test_extremos_do_tempo_reproduzem_as_imagens(self):
        self.assertEqual(
            morfismo(self.a, self.b, self.pontos, self.pontos, 0).dados,
            self.a.dados,
        )
        self.assertEqual(
            morfismo(self.a, self.b, self.pontos, self.pontos, 1).dados,
            self.b.dados,
        )

    def test_quadro_intermediario_combina_as_duas_imagens(self):
        resultado = morfismo(self.a, self.b, self.pontos, self.pontos, 0.5)
        self.assertEqual(resultado.dados, [8] * 16)

    def test_mistura_direta_e_previa_reduzida(self):
        self.assertEqual(misturar(self.a, self.b, 0.5).dados, [8] * 16)
        grande = ImagemCinza(40, 80, [100] * (40 * 80))
        previa = reduzir_para_limite(grande, 20)
        self.assertEqual((previa.largura, previa.altura), (10, 20))

    def test_imagens_diferentes_sao_ajustadas_sem_biblioteca(self):
        pequena = ImagemCinza(2, 2, [0, 50, 100, 150])
        pontos_pequena = pontos_padrao(2, 2)
        resultado = morfismo(self.a, pequena, self.pontos, pontos_pequena, 1)
        self.assertEqual(resultado.dados, redimensionar(pequena, 4, 4).dados)

    def test_pontos_colineares_sao_rejeitados(self):
        with self.assertRaises(ValueError):
            transformacao_afim([(0, 0), (1, 1), (2, 2)], self.pontos)


if __name__ == "__main__":
    unittest.main()
