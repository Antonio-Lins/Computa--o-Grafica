# Transformações 3D com matrizes 4x4.

from __future__ import annotations

import math
from collections.abc import Iterable, Sequence

from .matrizes import Matriz, aplicar, compor

Ponto3D = tuple[float, float, float]


def translacao(tx: float, ty: float, tz: float) -> Matriz:
    return [
        [1.0, 0.0, 0.0, tx],
        [0.0, 1.0, 0.0, ty],
        [0.0, 0.0, 1.0, tz],
        [0.0, 0.0, 0.0, 1.0],
    ]


def escala(sx: float, sy: float, sz: float) -> Matriz:
    return [
        [sx, 0.0, 0.0, 0.0],
        [0.0, sy, 0.0, 0.0],
        [0.0, 0.0, sz, 0.0],
        [0.0, 0.0, 0.0, 1.0],
    ]


def rotacao_x(angulo_graus: float) -> Matriz:
    angulo = math.radians(angulo_graus)
    c, s = math.cos(angulo), math.sin(angulo)
    return [
        [1.0, 0.0, 0.0, 0.0],
        [0.0, c, -s, 0.0],
        [0.0, s, c, 0.0],
        [0.0, 0.0, 0.0, 1.0],
    ]


def rotacao_y(angulo_graus: float) -> Matriz:
    angulo = math.radians(angulo_graus)
    c, s = math.cos(angulo), math.sin(angulo)
    return [
        [c, 0.0, s, 0.0],
        [0.0, 1.0, 0.0, 0.0],
        [-s, 0.0, c, 0.0],
        [0.0, 0.0, 0.0, 1.0],
    ]


def rotacao_z(angulo_graus: float) -> Matriz:
    angulo = math.radians(angulo_graus)
    c, s = math.cos(angulo), math.sin(angulo)
    return [
        [c, -s, 0.0, 0.0],
        [s, c, 0.0, 0.0],
        [0.0, 0.0, 1.0, 0.0],
        [0.0, 0.0, 0.0, 1.0],
    ]


def cisalhamento(
    xy: float = 0.0,
    xz: float = 0.0,
    yx: float = 0.0,
    yz: float = 0.0,
    zx: float = 0.0,
    zy: float = 0.0,
) -> Matriz:
    return [
        [1.0, xy, xz, 0.0],
        [yx, 1.0, yz, 0.0],
        [zx, zy, 1.0, 0.0],
        [0.0, 0.0, 0.0, 1.0],
    ]


def reflexao(plano: str) -> Matriz:
    fatores = {
        "xy": (1.0, 1.0, -1.0),
        "yz": (-1.0, 1.0, 1.0),
        "xz": (1.0, -1.0, 1.0),
        "origem": (-1.0, -1.0, -1.0),
    }
    try:
        return escala(*fatores[plano.lower()])
    except KeyError as erro:
        raise ValueError("Plano de reflexão deve ser xy, yz, xz ou origem") from erro


def aplicar_ponto(matriz: Sequence[Sequence[float]], ponto: Ponto3D) -> Ponto3D:
    x, y, z, w = aplicar(matriz, [ponto[0], ponto[1], ponto[2], 1.0])
    if abs(w) < 1e-12:
        raise ValueError("A transformação levou o ponto ao infinito")
    return x / w, y / w, z / w


def aplicar_pontos(
    matriz: Sequence[Sequence[float]], pontos: Iterable[Ponto3D]
) -> list[Ponto3D]:
    return [aplicar_ponto(matriz, ponto) for ponto in pontos]


def compor_transformacoes(matrizes: Iterable[Sequence[Sequence[float]]]) -> Matriz:
    return compor(matrizes, ordem=4)


def em_torno_de(
    matriz: Sequence[Sequence[float]], ponto_fixo: Ponto3D
) -> Matriz:
    px, py, pz = ponto_fixo
    return compor(
        [
            translacao(-px, -py, -pz),
            matriz,
            translacao(px, py, pz),
        ],
        ordem=4,
    )
