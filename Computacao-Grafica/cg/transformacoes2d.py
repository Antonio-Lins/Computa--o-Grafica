# Transformações 2D com matrizes 3x3.

from __future__ import annotations

import math
from collections.abc import Iterable, Sequence

from .matrizes import Matriz, aplicar, compor, multiplicar

Ponto2D = tuple[float, float]


def translacao(tx: float, ty: float) -> Matriz:
    return [[1.0, 0.0, tx], [0.0, 1.0, ty], [0.0, 0.0, 1.0]]


def escala(sx: float, sy: float) -> Matriz:
    return [[sx, 0.0, 0.0], [0.0, sy, 0.0], [0.0, 0.0, 1.0]]


def rotacao(angulo_graus: float) -> Matriz:
    angulo = math.radians(angulo_graus)
    cosseno = math.cos(angulo)
    seno = math.sin(angulo)
    return [[cosseno, -seno, 0.0], [seno, cosseno, 0.0], [0.0, 0.0, 1.0]]


def cisalhamento(shx: float = 0.0, shy: float = 0.0) -> Matriz:
    return [[1.0, shx, 0.0], [shy, 1.0, 0.0], [0.0, 0.0, 1.0]]


def reflexao(eixo: str) -> Matriz:
    matrizes = {
        "x": escala(1.0, -1.0),
        "y": escala(-1.0, 1.0),
        "origem": escala(-1.0, -1.0),
        "y=x": [[0.0, 1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]],
    }
    try:
        return matrizes[eixo.lower()]
    except KeyError as erro:
        raise ValueError("Eixo de reflexão deve ser x, y, origem ou y=x") from erro


# Faz a transformação em torno de um ponto fixo.
def em_torno_de(matriz: Sequence[Sequence[float]], ponto_fixo: Ponto2D) -> Matriz:
    px, py = ponto_fixo
    return compor(
        [translacao(-px, -py), matriz, translacao(px, py)], ordem=3
    )


def aplicar_ponto(matriz: Sequence[Sequence[float]], ponto: Ponto2D) -> Ponto2D:
    x, y, w = aplicar(matriz, [ponto[0], ponto[1], 1.0])
    if abs(w) < 1e-12:
        raise ValueError("A transformação levou o ponto ao infinito")
    return x / w, y / w


def aplicar_pontos(
    matriz: Sequence[Sequence[float]], pontos: Iterable[Ponto2D]
) -> list[Ponto2D]:
    return [aplicar_ponto(matriz, ponto) for ponto in pontos]


def compor_transformacoes(matrizes: Iterable[Sequence[Sequence[float]]]) -> Matriz:
    return compor(matrizes, ordem=3)


def rotacao_em_torno(angulo_graus: float, ponto_fixo: Ponto2D) -> Matriz:
    return em_torno_de(rotacao(angulo_graus), ponto_fixo)


def escala_em_torno(sx: float, sy: float, ponto_fixo: Ponto2D) -> Matriz:
    return em_torno_de(escala(sx, sy), ponto_fixo)
