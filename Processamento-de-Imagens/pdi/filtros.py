"""Oito filtros espaciais apresentados na aula 9."""

from __future__ import annotations

from dataclasses import dataclass
import math

from .modelo import ImagemCinza, limitar, nova_imagem


@dataclass(frozen=True)
class InfoFiltro:
    nome: str
    usa_tamanho: bool
    imagem_sugerida: str
    usa_alto_reforco: bool = False


FILTROS = {
    "media": InfoFiltro("Média", True, "Lenag.pgm"),
    "mediana": InfoFiltro("Mediana", True, "Lenasalp.pgm"),
    "passa_alta": InfoFiltro("Passa-alta básico", False, "lena.pgm ou Airplane.pgm"),
    "roberts": InfoFiltro("Roberts", False, "lena.pgm ou Airplane.pgm"),
    "roberts_cruzado": InfoFiltro("Roberts cruzado", False, "lena.pgm ou Airplane.pgm"),
    "prewitt": InfoFiltro("Prewitt", False, "lena.pgm ou Airplane.pgm"),
    "alto_reforco": InfoFiltro(
        "Alto reforço (high-boost)", True, "lena.pgm ou Airplane.pgm", True
    ),
    "sobel": InfoFiltro("Sobel", False, "lena.pgm ou Airplane.pgm"),
}

# Máscara 3x3 mostrada na aula 9: centro 9 e oito vizinhos -1.
MASCARA_PASSA_ALTA = [
    [-1, -1, -1],
    [-1, 9, -1],
    [-1, -1, -1],
]
PREWITT_X = [[-1, 0, 1], [-1, 0, 1], [-1, 0, 1]]
PREWITT_Y = [[-1, -1, -1], [0, 0, 0], [1, 1, 1]]
SOBEL_X = [[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]]
SOBEL_Y = [[-1, -2, -1], [0, 0, 0], [1, 2, 1]]


def _validar_tamanho(tamanho: int) -> None:
    if tamanho <= 0 or tamanho % 2 == 0:
        raise ValueError("O tamanho da janela deve ser ímpar e positivo")


def convolucao(
    imagem: ImagemCinza, mascara: list[list[float]], normalizar: bool = False
) -> ImagemCinza:
    tamanho = len(mascara)
    if tamanho == 0 or tamanho % 2 == 0 or any(len(linha) != tamanho for linha in mascara):
        raise ValueError("A máscara deve ser quadrada e de ordem ímpar")
    divisor = sum(sum(linha) for linha in mascara) if normalizar else 1
    if abs(divisor) < 1e-12:
        divisor = 1
    raio = tamanho // 2
    saida = nova_imagem(imagem.largura, imagem.altura)
    for y in range(imagem.altura):
        for x in range(imagem.largura):
            soma = 0.0
            for j, linha in enumerate(mascara):
                for i, coeficiente in enumerate(linha):
                    soma += coeficiente * imagem.obter(x + i - raio, y + j - raio)
            saida.definir(x, y, limitar(soma / divisor))
    return saida


def filtro_media(imagem: ImagemCinza, tamanho: int = 3) -> ImagemCinza:
    _validar_tamanho(tamanho)
    return convolucao(imagem, [[1] * tamanho for _ in range(tamanho)], True)


def filtro_mediana(imagem: ImagemCinza, tamanho: int = 3) -> ImagemCinza:
    _validar_tamanho(tamanho)
    raio = tamanho // 2
    saida = nova_imagem(imagem.largura, imagem.altura)
    for y in range(imagem.altura):
        for x in range(imagem.largura):
            vizinhanca = [
                imagem.obter(x + dx, y + dy)
                for dy in range(-raio, raio + 1)
                for dx in range(-raio, raio + 1)
            ]
            vizinhanca.sort()
            saida.definir(x, y, vizinhanca[len(vizinhanca) // 2])
    return saida


def filtro_passa_alta(imagem: ImagemCinza) -> ImagemCinza:
    return convolucao(imagem, MASCARA_PASSA_ALTA)


def filtro_roberts(imagem: ImagemCinza) -> ImagemCinza:
    saida = nova_imagem(imagem.largura, imagem.altura)
    for y in range(imagem.altura):
        for x in range(imagem.largura):
            z5 = imagem.obter(x, y)
            gx = z5 - imagem.obter(x, y + 1)
            gy = z5 - imagem.obter(x + 1, y)
            saida.definir(x, y, limitar(abs(gx) + abs(gy)))
    return saida


def filtro_roberts_cruzado(imagem: ImagemCinza) -> ImagemCinza:
    saida = nova_imagem(imagem.largura, imagem.altura)
    for y in range(imagem.altura):
        for x in range(imagem.largura):
            gx = imagem.obter(x, y) - imagem.obter(x + 1, y + 1)
            gy = imagem.obter(x + 1, y) - imagem.obter(x, y + 1)
            saida.definir(x, y, limitar(abs(gx) + abs(gy)))
    return saida


def _gradiente(
    imagem: ImagemCinza,
    mascara_x: list[list[int]],
    mascara_y: list[list[int]],
    usar_hipotenusa: bool,
) -> ImagemCinza:
    saida = nova_imagem(imagem.largura, imagem.altura)
    for y in range(imagem.altura):
        for x in range(imagem.largura):
            gx = gy = 0
            for j in range(3):
                for i in range(3):
                    valor = imagem.obter(x + i - 1, y + j - 1)
                    gx += mascara_x[j][i] * valor
                    gy += mascara_y[j][i] * valor
            magnitude = math.hypot(gx, gy) if usar_hipotenusa else abs(gx) + abs(gy)
            saida.definir(x, y, limitar(magnitude))
    return saida


def filtro_prewitt(imagem: ImagemCinza) -> ImagemCinza:
    return _gradiente(imagem, PREWITT_X, PREWITT_Y, False)


def filtro_alto_reforco(
    imagem: ImagemCinza, a: float = 1.5, tamanho: int = 3
) -> ImagemCinza:
    if a <= 1:
        raise ValueError("Na filtragem de alto reforço, A deve ser maior que 1")
    suavizada = filtro_media(imagem, tamanho)
    saida = nova_imagem(imagem.largura, imagem.altura)
    for indice, original in enumerate(imagem.dados):
        mascara_nitidez = original - suavizada.dados[indice]
        saida.dados[indice] = limitar(original + a * mascara_nitidez)
    return saida


def filtro_sobel(imagem: ImagemCinza) -> ImagemCinza:
    return _gradiente(imagem, SOBEL_X, SOBEL_Y, True)


def aplicar_filtro(
    imagem: ImagemCinza, chave: str, tamanho: int = 3, a: float = 1.5
) -> ImagemCinza:
    if chave == "media":
        return filtro_media(imagem, tamanho)
    if chave == "mediana":
        return filtro_mediana(imagem, tamanho)
    if chave == "passa_alta":
        return filtro_passa_alta(imagem)
    if chave == "roberts":
        return filtro_roberts(imagem)
    if chave == "roberts_cruzado":
        return filtro_roberts_cruzado(imagem)
    if chave == "prewitt":
        return filtro_prewitt(imagem)
    if chave == "alto_reforco":
        return filtro_alto_reforco(imagem, a, tamanho)
    if chave == "sobel":
        return filtro_sobel(imagem)
    raise ValueError(f"Filtro desconhecido: {chave}")
