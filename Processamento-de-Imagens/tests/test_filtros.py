import unittest

from pdi.filtros import (
    FILTROS,
    MASCARA_PASSA_ALTA,
    aplicar_filtro,
    filtro_alto_reforco,
    filtro_media,
    filtro_mediana,
)
from pdi.modelo import ImagemCinza


class TestFiltrosAula9(unittest.TestCase):
    def setUp(self):
        self.imagem = ImagemCinza(
            5,
            5,
            [
                10, 10, 10, 10, 10,
                10, 20, 20, 20, 10,
                10, 20, 255, 20, 10,
                10, 20, 20, 20, 10,
                10, 10, 10, 10, 10,
            ],
        )

    def test_sao_exatamente_os_oito_filtros_da_aula(self):
        self.assertEqual(
            set(FILTROS),
            {
                "media", "mediana", "passa_alta", "roberts",
                "roberts_cruzado", "prewitt", "alto_reforco", "sobel",
            },
        )

    def test_mascara_passa_alta_da_aula(self):
        self.assertEqual(MASCARA_PASSA_ALTA[1][1], 9)
        self.assertEqual(sum(map(sum, MASCARA_PASSA_ALTA)), 1)
        self.assertEqual(
            [valor for linha in MASCARA_PASSA_ALTA for valor in linha].count(-1),
            8,
        )

    def test_media_e_mediana_reduzem_impulso(self):
        centro = 2 * self.imagem.largura + 2
        self.assertLess(filtro_media(self.imagem, 3).dados[centro], 255)
        self.assertEqual(filtro_mediana(self.imagem, 3).dados[centro], 20)

    def test_alto_reforco_segue_formula_da_aula(self):
        uniforme = ImagemCinza(3, 3, [100] * 9)
        self.assertEqual(filtro_alto_reforco(uniforme, 1.5, 3).dados, [100] * 9)
        with self.assertRaises(ValueError):
            filtro_alto_reforco(uniforme, 1.0, 3)

    def test_todos_retornam_pixels_de_8_bits(self):
        for chave in FILTROS:
            with self.subTest(filtro=chave):
                resultado = aplicar_filtro(self.imagem, chave, 3, 1.5)
                self.assertEqual(
                    (resultado.largura, resultado.altura),
                    (self.imagem.largura, self.imagem.altura),
                )
                self.assertTrue(all(0 <= valor <= 255 for valor in resultado.dados))


if __name__ == "__main__":
    unittest.main()
