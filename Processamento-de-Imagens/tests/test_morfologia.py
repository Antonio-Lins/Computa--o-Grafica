import unittest

from pdi.modelo import ImagemCinza
from pdi.morfologia import (
    BRANCO,
    OPERACOES_BINARIAS,
    OPERACOES_CINZA,
    PRETO,
    aplicar_morfologia,
    elemento_estruturante,
    hit_or_miss_binario,
)


def contar_pretos(imagem):
    return imagem.dados.count(PRETO)


class TestMorfologiaAula10(unittest.TestCase):
    def setUp(self):
        dados = [BRANCO] * 25
        for y in range(1, 4):
            for x in range(1, 4):
                dados[y * 5 + x] = PRETO
        self.bloco = ImagemCinza(5, 5, dados)

    def test_lista_completa_de_operadores(self):
        self.assertEqual(
            set(OPERACOES_BINARIAS),
            {
                "dilatacao", "erosao", "abertura", "fechamento",
                "fronteira_interna", "fronteira_externa", "gradiente",
                "top_hat", "bottom_hat", "hit_or_miss",
            },
        )
        self.assertEqual(set(OPERACOES_CINZA), set(OPERACOES_BINARIAS) - {"hit_or_miss"})

    def test_dilatacao_expande_e_erosao_encolhe_objeto_preto(self):
        dilatada = aplicar_morfologia(self.bloco, "binaria", "quadrado_3", "dilatacao")
        erodida = aplicar_morfologia(self.bloco, "binaria", "quadrado_3", "erosao")
        self.assertEqual(contar_pretos(dilatada), 25)
        self.assertEqual(contar_pretos(erodida), 1)

    def test_fronteiras_interna_externa_e_gradiente(self):
        interna = aplicar_morfologia(self.bloco, "binaria", "quadrado_3", "fronteira_interna")
        externa = aplicar_morfologia(self.bloco, "binaria", "quadrado_3", "fronteira_externa")
        gradiente = aplicar_morfologia(self.bloco, "binaria", "quadrado_3", "gradiente")
        self.assertEqual(contar_pretos(interna), 8)
        self.assertEqual(contar_pretos(externa), 16)
        self.assertEqual(contar_pretos(gradiente), 24)

    def test_hit_or_miss_detecta_cruz(self):
        dados = [BRANCO] * 25
        for x, y in ((2, 2), (1, 2), (3, 2), (2, 1), (2, 3)):
            dados[y * 5 + x] = PRETO
        imagem = ImagemCinza(5, 5, dados)
        resultado = hit_or_miss_binario(imagem, elemento_estruturante("cruz_3"))
        self.assertEqual(resultado.dados[2 * 5 + 2], PRETO)
        self.assertEqual(contar_pretos(resultado), 1)

    def test_operadores_em_nivel_de_cinza(self):
        imagem = ImagemCinza(3, 3, [0, 20, 40, 60, 80, 100, 120, 140, 160])
        for operacao in OPERACOES_CINZA:
            with self.subTest(operacao=operacao):
                resultado = aplicar_morfologia(
                    imagem, "cinza", "cruz_3", operacao
                )
                self.assertEqual((resultado.largura, resultado.altura), (3, 3))


if __name__ == "__main__":
    unittest.main()
