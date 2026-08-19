import tempfile
import unittest
from pathlib import Path

from pdi.arquivos import bytes_png, carregar_imagem, ler_pbm, ler_pgm


class TestNetpbm(unittest.TestCase):
    def test_pgm_p2_com_comentario(self):
        imagem = ler_pgm(b"P2\n# exemplo\n3 2\n15\n0 3 6 9 12 15\n")
        self.assertEqual((imagem.largura, imagem.altura), (3, 2))
        self.assertEqual(imagem.dados, [0, 51, 102, 153, 204, 255])

    def test_pgm_p5_de_8_e_16_bits(self):
        oito = ler_pgm(b"P5\n2 1\n255\n" + bytes([10, 240]))
        dezesseis = ler_pgm(b"P5\r\n2 1\r\n1023\r\n" + bytes([0, 0, 3, 255]))
        self.assertEqual(oito.dados, [10, 240])
        self.assertEqual(dezesseis.dados, [0, 255])

    def test_pbm_mantem_objeto_preto(self):
        imagem = ler_pbm(b"P1\n3 2\n0 1 0\n1 1 0\n")
        self.assertEqual(imagem.dados, [255, 0, 255, 0, 0, 255])

    def test_carrega_por_extensao(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = Path(pasta) / "teste.pgm"
            caminho.write_bytes(b"P2\n1 1\n255\n80\n")
            self.assertEqual(carregar_imagem(caminho).dados, [80])

    def test_png_gerado_tem_assinatura_valida(self):
        imagem = ler_pgm(b"P2\n1 1\n255\n80\n")
        self.assertTrue(bytes_png(imagem).startswith(b"\x89PNG\r\n\x1a\n"))


if __name__ == "__main__":
    unittest.main()
