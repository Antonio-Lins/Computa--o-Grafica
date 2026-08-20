# Algoritmos para desenhar circunferências.

from __future__ import annotations

import math

Pixel = tuple[int, int]


# Calcula os oito pontos simétricos e remove os repetidos.
def pontos_simetria_8(xc: int, yc: int, x: int, y: int) -> list[Pixel]:
    candidatos = (
        (xc + x, yc + y),
        (xc + y, yc + x),
        (xc + y, yc - x),
        (xc + x, yc - y),
        (xc - x, yc - y),
        (xc - y, yc - x),
        (xc - y, yc + x),
        (xc - x, yc + y),
    )
    return list(dict.fromkeys(candidatos))


def _validar_raio(raio: int) -> None:
    if raio < 0:
        raise ValueError("O raio não pode ser negativo")


def _acumular(destino: list[Pixel], vistos: set[Pixel], pontos: list[Pixel]) -> None:
    for ponto in pontos:
        if ponto not in vistos:
            vistos.add(ponto)
            destino.append(ponto)


# Calcula a circunferência usando y = sqrt(r²-x²).
# Sem otimização: varre X de -raio até +raio para evidenciar falhas.
def equacao_explicita(xc: int, yc: int, raio: int) -> list[Pixel]:
    _validar_raio(raio)
    if raio == 0:
        return [(xc, yc)]

    pixels: list[Pixel] = []
    vistos: set[Pixel] = set()
    
    # Implementação bruta ensinada nos livros
    for x in range(-raio, raio + 1):
        y = round(math.sqrt(max(0, raio * raio - x * x)))
        # Adiciona a metade de cima e a metade de baixo
        _acumular(pixels, vistos, [(xc + x, yc + y), (xc + x, yc - y)])
        
    return pixels


# Calcula usando senos e cossenos de 0 a 360 graus.
# Sem otimização: uso fixo de 360 graus, evidenciando falhas em raios grandes.
def trigonometrica(xc: int, yc: int, raio: int) -> list[Pixel]:
    _validar_raio(raio)
    if raio == 0:
        return [(xc, yc)]

    pixels: list[Pixel] = []
    vistos: set[Pixel] = set()
    
    # Implementação bruta: 360 amostras fixas
    for graus in range(360):
        angulo = math.radians(graus)
        x = round(raio * math.cos(angulo))
        y = round(raio * math.sin(angulo))
        _acumular(pixels, vistos, [(xc + x, yc + y)])
        
    return pixels


# Ponto Médio da circunferência, começando com d = 1 - raio.
def ponto_medio(xc: int, yc: int, raio: int) -> list[Pixel]:
    _validar_raio(raio)
    if raio == 0:
        return [(xc, yc)]

    x = 0
    y = raio
    decisao = 1 - raio
    pixels: list[Pixel] = []
    vistos: set[Pixel] = set()

    while x <= y:
        _acumular(pixels, vistos, pontos_simetria_8(xc, yc, x, y))
        if decisao < 0:  # escolhe E
            decisao += 2 * x + 3
        else:  # escolhe SE
            decisao += 2 * (x - y) + 5
            y -= 1
        x += 1
    return pixels
