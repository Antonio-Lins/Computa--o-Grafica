# Transformações de imagens usando mapeamento inverso.

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from typing import Generic, TypeVar

from .matrizes import Matriz
from .transformacoes2d import (
    cisalhamento,
    em_torno_de,
    escala,
    reflexao,
    rotacao,
    translacao,
)

T = TypeVar("T")


@dataclass(frozen=True)
class ImagemTransformada(Generic[T]):
    pixels: list[list[T]]
    origem_x: int
    origem_y: int

    @property
    def largura(self) -> int:
        return len(self.pixels[0]) if self.pixels else 0

    @property
    def altura(self) -> int:
        return len(self.pixels)


def _validar_imagem(imagem: list[list[T]]) -> tuple[int, int]:
    if not imagem or not imagem[0]:
        raise ValueError("A imagem não pode ser vazia")
    largura = len(imagem[0])
    if any(len(linha) != largura for linha in imagem):
        raise ValueError("Todas as linhas da imagem devem ter a mesma largura")
    return largura, len(imagem)


def _aplicar(matriz: Matriz, x: float, y: float) -> tuple[float, float]:
    w = matriz[2][0] * x + matriz[2][1] * y + matriz[2][2]
    if abs(w) < 1e-12:
        raise ValueError("Transformação inválida: coordenada homogênea nula")
    return (
        (matriz[0][0] * x + matriz[0][1] * y + matriz[0][2]) / w,
        (matriz[1][0] * x + matriz[1][1] * y + matriz[1][2]) / w,
    )


def _inversa_afim(matriz: Matriz) -> Matriz:
    if len(matriz) != 3 or any(len(linha) != 3 for linha in matriz):
        raise ValueError("A transformação de imagem deve ser uma matriz 3×3")
    if abs(matriz[2][0]) > 1e-12 or abs(matriz[2][1]) > 1e-12:
        raise ValueError("Somente transformações afins são aceitas")
    a, b, tx = matriz[0]
    c, d, ty = matriz[1]
    determinante = a * d - b * c
    if abs(determinante) < 1e-12:
        raise ValueError("A transformação não pode ter escala nula")
    return [
        [d / determinante, -b / determinante, (b * ty - d * tx) / determinante],
        [-c / determinante, a / determinante, (c * tx - a * ty) / determinante],
        [0.0, 0.0, 1.0],
    ]


# Calcula o novo tamanho e busca cada pixel na imagem original.
# Isso evita buracos e não corta o resultado.
def transformar(
    imagem: list[list[T]], matriz: Matriz, fundo: T
) -> ImagemTransformada[T]:
    largura, altura = _validar_imagem(imagem)
    cantos = [
        _aplicar(matriz, x, y)
        for x, y in ((0.0, 0.0), (largura, 0.0), (largura, altura), (0.0, altura))
    ]
    xmin = math.floor(min(x for x, _ in cantos) + 1e-9)
    ymin = math.floor(min(y for _, y in cantos) + 1e-9)
    xmax = math.ceil(max(x for x, _ in cantos) - 1e-9)
    ymax = math.ceil(max(y for _, y in cantos) - 1e-9)
    nova_largura = max(1, xmax - xmin)
    nova_altura = max(1, ymax - ymin)
    inversa = _inversa_afim(matriz)
    destino = [[fundo for _ in range(nova_largura)] for _ in range(nova_altura)]

    for yd in range(nova_altura):
        for xd in range(nova_largura):
            mundo_x = xmin + xd + 0.5
            mundo_y = ymin + yd + 0.5
            origem_x, origem_y = _aplicar(inversa, mundo_x, mundo_y)
            coluna = math.floor(origem_x)
            linha = math.floor(origem_y)
            if 0 <= coluna < largura and 0 <= linha < altura:
                destino[yd][xd] = imagem[linha][coluna]

    return ImagemTransformada(destino, xmin, ymin)


def matriz_escala(sx: float, sy: float) -> Matriz:
    return escala(sx, sy)


def matriz_translacao(tx: float, ty: float) -> Matriz:
    return translacao(tx, ty)


def matriz_reflexao_horizontal(largura: int) -> Matriz:
    return em_torno_de(reflexao("y"), (largura / 2, 0.0))


def matriz_reflexao_vertical(altura: int) -> Matriz:
    return em_torno_de(reflexao("x"), (0.0, altura / 2))


def matriz_cisalhamento(shx: float, shy: float = 0.0) -> Matriz:
    return cisalhamento(shx, shy)


def matriz_rotacao_centro(
    angulo_graus: float, largura: int, altura: int
) -> Matriz:
    return em_torno_de(rotacao(angulo_graus), (largura / 2, altura / 2))


# Letra F usada quando o arquivo PBM não está disponível.
def caractere_binario_padrao() -> list[list[int]]:
    linhas = [
        "1111111",
        "1000000",
        "1000000",
        "1111100",
        "1000000",
        "1000000",
        "1000000",
        "1000000",
        "1000000",
    ]
    return [[int(valor) for valor in linha] for linha in linhas]


# Carrega uma imagem binária PBM no formato P1.
def carregar_pbm(caminho: str | Path) -> list[list[int]]:
    tokens = _tokens_netpbm(caminho)
    if len(tokens) < 3 or tokens[0] != "P1":
        raise ValueError("O arquivo deve estar no formato PBM ASCII P1")
    largura, altura = int(tokens[1]), int(tokens[2])
    valores = [int(valor) for valor in tokens[3:]]
    if largura <= 0 or altura <= 0 or len(valores) != largura * altura:
        raise ValueError("Dimensões ou quantidade de pixels PBM inválidas")
    if any(valor not in (0, 1) for valor in valores):
        raise ValueError("Uma imagem PBM P1 só pode conter pixels 0 e 1")
    return [
        valores[inicio : inicio + largura]
        for inicio in range(0, len(valores), largura)
    ]


def _tokens_netpbm(caminho: str | Path) -> list[str]:
    tokens: list[str] = []
    for linha in Path(caminho).read_text(encoding="utf-8").splitlines():
        tokens.extend(linha.split("#", 1)[0].split())
    return tokens


# Carrega tons de cinza PGM ASCII P2 e normaliza a faixa para 0..255.
def carregar_pgm(caminho: str | Path) -> list[list[int]]:
    tokens = _tokens_netpbm(caminho)
    if len(tokens) < 4 or tokens[0] != "P2":
        raise ValueError("O arquivo deve estar no formato PGM ASCII P2")
    largura, altura, maximo = map(int, tokens[1:4])
    valores = [int(valor) for valor in tokens[4:]]
    if largura <= 0 or altura <= 0 or not 0 < maximo <= 65535:
        raise ValueError("Dimensões ou valor máximo PGM inválidos")
    if len(valores) != largura * altura:
        raise ValueError("Quantidade de pixels PGM inválida")
    if any(valor < 0 or valor > maximo for valor in valores):
        raise ValueError("Pixel PGM fora da faixa declarada")
    if maximo != 255:
        valores = [round(valor * 255 / maximo) for valor in valores]
    return [
        valores[inicio : inicio + largura]
        for inicio in range(0, len(valores), largura)
    ]
