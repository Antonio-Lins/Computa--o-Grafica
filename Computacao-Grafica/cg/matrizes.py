# Operações com matrizes usadas nas transformações.

from __future__ import annotations

from collections.abc import Iterable, Sequence

Matriz = list[list[float]]


def identidade(ordem: int) -> Matriz:
    if ordem <= 0:
        raise ValueError("A ordem da matriz deve ser positiva")
    return [
        [1.0 if linha == coluna else 0.0 for coluna in range(ordem)]
        for linha in range(ordem)
    ]


# Multiplicação de matrizes.
def multiplicar(a: Sequence[Sequence[float]], b: Sequence[Sequence[float]]) -> Matriz:
    if not a or not b or not a[0] or not b[0]:
        raise ValueError("As matrizes não podem ser vazias")
    colunas_a = len(a[0])
    linhas_b = len(b)
    if any(len(linha) != colunas_a for linha in a):
        raise ValueError("A matriz A não é retangular")
    colunas_b = len(b[0])
    if any(len(linha) != colunas_b for linha in b):
        raise ValueError("A matriz B não é retangular")
    if colunas_a != linhas_b:
        raise ValueError("Dimensões incompatíveis para multiplicação")

    return [
        [
            sum(a[linha][k] * b[k][coluna] for k in range(colunas_a))
            for coluna in range(colunas_b)
        ]
        for linha in range(len(a))
    ]


# Multiplica a matriz por um vetor-coluna.
def aplicar(matriz: Sequence[Sequence[float]], vetor: Sequence[float]) -> list[float]:
    resultado = multiplicar(matriz, [[valor] for valor in vetor])
    return [linha[0] for linha in resultado]


# A lista [A, B] aplica primeiro A e depois B, formando B.A.
def compor(matrizes: Iterable[Sequence[Sequence[float]]], ordem: int) -> Matriz:
    composta = identidade(ordem)
    for matriz in matrizes:
        composta = multiplicar(matriz, composta)
    return composta
