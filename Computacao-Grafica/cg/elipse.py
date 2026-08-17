# Ponto Médio para desenhar elipses.

from __future__ import annotations

from .retas import ponto_medio as reta_ponto_medio

Pixel = tuple[int, int]


def _simetria_4(xc: int, yc: int, x: int, y: int) -> list[Pixel]:
    return list(
        dict.fromkeys(
            (
                (xc + x, yc + y),
                (xc - x, yc + y),
                (xc - x, yc - y),
                (xc + x, yc - y),
            )
        )
    )


# A elipse é calculada em duas regiões e completada por simetria.
def ponto_medio(xc: int, yc: int, rx: int, ry: int) -> list[Pixel]:
    if rx < 0 or ry < 0:
        raise ValueError("Os semieixos não podem ser negativos")
    if rx == 0 and ry == 0:
        return [(xc, yc)]
    if rx == 0:
        return reta_ponto_medio(xc, yc - ry, xc, yc + ry)
    if ry == 0:
        return reta_ponto_medio(xc - rx, yc, xc + rx, yc)

    rx2 = rx * rx
    ry2 = ry * ry
    x = 0
    y = ry
    dx = 0
    dy = 2 * rx2 * y
    decisao_1 = ry2 - rx2 * ry + 0.25 * rx2
    pixels: list[Pixel] = []
    vistos: set[Pixel] = set()

    def adicionar() -> None:
        for pixel in _simetria_4(xc, yc, x, y):
            if pixel not in vistos:
                vistos.add(pixel)
                pixels.append(pixel)

    # Região 1: x avança a cada repetição.
    while dx < dy:
        adicionar()
        x += 1
        dx += 2 * ry2
        if decisao_1 < 0:
            decisao_1 += dx + ry2
        else:
            y -= 1
            dy -= 2 * rx2
            decisao_1 += dx - dy + ry2

    # Região 2: y passa a ser o eixo principal.
    decisao_2 = (
        ry2 * (x + 0.5) * (x + 0.5)
        + rx2 * (y - 1) * (y - 1)
        - rx2 * ry2
    )
    while y >= 0:
        adicionar()
        y -= 1
        dy -= 2 * rx2
        if decisao_2 > 0:
            decisao_2 += rx2 - dy
        else:
            x += 1
            dx += 2 * ry2
            decisao_2 += dx - dy + rx2

    # Elipses muito achatadas podem terminar a região 2 um pixel antes do
    # extremo horizontal. Os quatro extremos pertencem à curva por definição.
    for pixel in _simetria_4(xc, yc, rx, 0) + _simetria_4(xc, yc, 0, ry):
        if pixel not in vistos:
            vistos.add(pixel)
            pixels.append(pixel)

    return pixels
