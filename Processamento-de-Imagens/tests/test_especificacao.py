import unittest
from pathlib import Path

from pdi.arquivos import carregar_imagem


class TestEspecificacao(unittest.TestCase):
    def test_quatro_imagens_fornecidas_estao_no_projeto(self):
        pasta = Path(__file__).resolve().parent.parent / "imagens"
        esperadas = {
            "Airplane.pgm": (256, 256),
            "lena.pgm": (256, 256),
            "Lenag.pgm": (243, 243),
            "Lenasalp.pgm": (243, 243),
        }
        for nome, dimensoes in esperadas.items():
            with self.subTest(imagem=nome):
                imagem = carregar_imagem(pasta / nome)
                self.assertEqual((imagem.largura, imagem.altura), dimensoes)

    def test_fotos_do_morfismo_estao_no_projeto(self):
        pasta = Path(__file__).resolve().parent.parent / "imagens"
        for nome in ("retrato_crianca.pgm", "retrato_adulto.pgm"):
            with self.subTest(imagem=nome):
                imagem = carregar_imagem(pasta / nome)
                self.assertGreater(imagem.largura, 0)
                self.assertGreater(imagem.altura, 0)

    def test_nao_importa_biblioteca_de_processamento_de_imagens(self):
        raiz = Path(__file__).resolve().parent.parent
        proibidos = ("import cv2", "import numpy", "from PIL", "import skimage", "import imageio")
        codigo = "\n".join(
            caminho.read_text(encoding="utf-8")
            for caminho in (raiz / "pdi").glob("*.py")
        )
        for trecho in proibidos:
            self.assertNotIn(trecho, codigo)


if __name__ == "__main__":
    unittest.main()
