"""Estrutura básica de uma imagem em tons de cinza."""

from __future__ import annotations


class ImagemCinza:
    __slots__ = ("largura", "altura", "dados")

    def __init__(
        self, largura: int, altura: int, dados: list[int] | None = None
    ) -> None:
        if largura <= 0 or altura <= 0:
            raise ValueError("A imagem deve ter largura e altura positivas")
        quantidade = largura * altura
        if dados is None:
            dados = [0] * quantidade
        if len(dados) != quantidade:
            raise ValueError("A quantidade de pixels não corresponde às dimensões")
        if any(not isinstance(valor, int) or not 0 <= valor <= 255 for valor in dados):
            raise ValueError("Cada pixel deve ser um inteiro entre 0 e 255")
        self.largura = largura
        self.altura = altura
        self.dados = dados

    def copiar(self) -> "ImagemCinza":
        return ImagemCinza(self.largura, self.altura, list(self.dados))

    def indice(self, x: int, y: int) -> int:
        return y * self.largura + x

    def obter(self, x: int, y: int) -> int:
        """Lê um pixel replicando a borda, como indicado na aula 8."""
        x = min(max(x, 0), self.largura - 1)
        y = min(max(y, 0), self.altura - 1)
        return self.dados[self.indice(x, y)]

    def definir(self, x: int, y: int, valor: int) -> None:
        self.dados[self.indice(x, y)] = valor


def nova_imagem(largura: int, altura: int, valor: int = 0) -> ImagemCinza:
    valor = limitar(valor)
    return ImagemCinza(largura, altura, [valor] * (largura * altura))


def limitar(valor: float, minimo: int = 0, maximo: int = 255) -> int:
    return min(maximo, max(minimo, round(valor)))


def mesmas_dimensoes(a: ImagemCinza, b: ImagemCinza) -> bool:
    return a.largura == b.largura and a.altura == b.altura
