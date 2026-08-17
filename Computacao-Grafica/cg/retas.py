# Algoritmos para desenhar segmentos de reta pixel a pixel.

from __future__ import annotations

import math

Pixel = tuple[int, int]


# Arredonda valores positivos e negativos do mesmo jeito.
def _arredondar(valor: float) -> int:
    if valor >= 0:
        return math.floor(valor + 0.5)
    return math.ceil(valor - 0.5)


# Algoritmo DDA.
def dda(x1: int, y1: int, x2: int, y2: int) -> list[Pixel]:
    dx = x2 - x1
    dy = y2 - y1
    passos = max(abs(dx), abs(dy))
    if passos == 0:
        return [(x1, y1)]

    incremento_x = dx / passos
    incremento_y = dy / passos
    x = float(x1)
    y = float(y1)
    pixels: list[Pixel] = []

    for _ in range(passos + 1):
        pixel = (_arredondar(x), _arredondar(y))
        if not pixels or pixel != pixels[-1]:
            pixels.append(pixel)
        x += incremento_x
        y += incremento_y
    return pixels


# Bresenham/Ponto Médio para os oito oitantes.
def ponto_medio(x1: int, y1: int, x2: int, y2: int) -> list[Pixel]:
    # Mantém o mesmo resultado quando os extremos são trocados.
    if (x1, y1) > (x2, y2):
        return list(reversed(ponto_medio(x2, y2, x1, y1)))

    x, y = x1, y1
    dx = abs(x2 - x1)
    dy = abs(y2 - y1)
    sx = 1 if x1 < x2 else -1
    sy = 1 if y1 < y2 else -1
    erro = dx - dy
    pixels: list[Pixel] = []

    while True:
        pixels.append((x, y))
        if x == x2 and y == y2:
            break

        dobro_erro = 2 * erro
        if dobro_erro > -dy:
            erro -= dy
            x += sx
        if dobro_erro < dx:
            erro += dx
            y += sy

    return pixels


# Os dois nomes apontam para o mesmo algoritmo.
bresenham = ponto_medio
