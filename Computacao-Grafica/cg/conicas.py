# Funções para desenhar parábola, hipérbole e elipse.

from __future__ import annotations

import math

from .elipse import ponto_medio as elipse_ponto_medio
from .retas import ponto_medio as reta_ponto_medio

Pixel = tuple[int, int]


def _juntar_segmentos(pontos: list[Pixel]) -> list[Pixel]:
    pixels: list[Pixel] = []
    vistos: set[Pixel] = set()
    for inicio, fim in zip(pontos, pontos[1:]):
        for pixel in reta_ponto_medio(*inicio, *fim):
            if pixel not in vistos:
                vistos.add(pixel)
                pixels.append(pixel)
    if len(pontos) == 1:
        return pontos.copy()
    return pixels


# Parábola na forma x² = 4py.
def parabola(
    xc: int, yc: int, parametro: float, alcance_x: int
) -> list[Pixel]:
    if parametro == 0:
        raise ValueError("O parâmetro focal p não pode ser zero")
    if alcance_x < 0:
        raise ValueError("O alcance deve ser não negativo")
    amostras = [
        (xc + x, round(yc + (x * x) / (4 * parametro)))
        for x in range(-alcance_x, alcance_x + 1)
    ]
    return _juntar_segmentos(amostras)


# Hipérbole na forma x²/a² - y²/b² = 1.
def hiperbole(
    xc: int, yc: int, a: int, b: int, alcance_x: int
) -> list[Pixel]:
    if a <= 0 or b <= 0:
        raise ValueError("Os semieixos da hipérbole devem ser positivos")
    if alcance_x < a:
        raise ValueError("O alcance de x deve ser maior ou igual a a")

    ramos: list[list[Pixel]] = [[], [], [], []]
    for x in range(a, alcance_x + 1):
        y = round(b * math.sqrt((x * x) / (a * a) - 1))
        ramos[0].append((xc + x, yc + y))
        ramos[1].append((xc + x, yc - y))
        ramos[2].append((xc - x, yc + y))
        ramos[3].append((xc - x, yc - y))

    pixels: list[Pixel] = []
    vistos: set[Pixel] = set()
    for ramo in ramos:
        for pixel in _juntar_segmentos(ramo):
            if pixel not in vistos:
                vistos.add(pixel)
                pixels.append(pixel)
    return pixels


# A elipse usa o mesmo algoritmo do Ponto Médio.
def elipse(xc: int, yc: int, a: int, b: int) -> list[Pixel]:
    return elipse_ponto_medio(xc, yc, a, b)
