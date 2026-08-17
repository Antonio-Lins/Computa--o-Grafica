# Curva de Bézier cúbica com quatro pontos de controle.

from __future__ import annotations

from collections.abc import Sequence

Ponto = tuple[float, float]


def ponto_cubico(controle: Sequence[Ponto], t: float) -> Ponto:
    if len(controle) != 4:
        raise ValueError("Uma Bézier cúbica exige exatamente quatro pontos")
    if not 0.0 <= t <= 1.0:
        raise ValueError("O parâmetro t deve pertencer ao intervalo [0, 1]")

    p0, p1, p2, p3 = controle
    u = 1.0 - t
    b0 = u**3
    b1 = 3 * u * u * t
    b2 = 3 * u * t * t
    b3 = t**3
    return (
        b0 * p0[0] + b1 * p1[0] + b2 * p2[0] + b3 * p3[0],
        b0 * p0[1] + b1 * p1[1] + b2 * p2[1] + b3 * p3[1],
    )


def curva_cubica(controle: Sequence[Ponto], segmentos: int = 100) -> list[Ponto]:
    if segmentos <= 0:
        raise ValueError("A quantidade de segmentos deve ser positiva")
    return [ponto_cubico(controle, indice / segmentos) for indice in range(segmentos + 1)]
