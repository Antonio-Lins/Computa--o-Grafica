# Projeção isométrica e dados do cubo.

from __future__ import annotations

import math
from collections.abc import Iterable

from .transformacoes3d import Ponto3D

Ponto2D = tuple[float, float]


# Projeção paralela com os três eixos separados por 120 graus.
def isometrica(ponto: Ponto3D) -> Ponto2D:
    x, y, z = ponto
    cosseno_30 = math.sqrt(3) / 2
    seno_30 = 0.5
    return (x - z) * cosseno_30, y - (x + z) * seno_30


def projetar_pontos(pontos: Iterable[Ponto3D]) -> list[Ponto2D]:
    return [isometrica(ponto) for ponto in pontos]


# Cria os oito vértices e as doze arestas do cubo.
def cubo(
    origem: Ponto3D = (0.0, 0.0, 0.0), tamanho: float = 1.0
) -> tuple[list[Ponto3D], list[tuple[int, int]]]:
    if tamanho <= 0:
        raise ValueError("O tamanho do cubo deve ser positivo")
    ox, oy, oz = origem
    vertices = [
        (ox + dx * tamanho, oy + dy * tamanho, oz + dz * tamanho)
        for dz in (0.0, 1.0)
        for dy in (0.0, 1.0)
        for dx in (0.0, 1.0)
    ]
    arestas = [
        (0, 1),
        (0, 2),
        (0, 4),
        (1, 3),
        (1, 5),
        (2, 3),
        (2, 6),
        (3, 7),
        (4, 5),
        (4, 6),
        (5, 7),
        (6, 7),
    ]
    return vertices, arestas
