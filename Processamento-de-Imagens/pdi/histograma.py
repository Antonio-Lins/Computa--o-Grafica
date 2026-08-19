"""Cálculo e equalização de histograma."""

from __future__ import annotations

from .modelo import ImagemCinza


def calcular_histograma(imagem: ImagemCinza) -> list[int]:
    histograma = [0] * 256
    for valor in imagem.dados:
        histograma[valor] += 1
    return histograma


def equalizar_histograma(imagem: ImagemCinza) -> ImagemCinza:
    histograma = calcular_histograma(imagem)
    total = len(imagem.dados)
    acumulado = 0
    tabela = [0] * 256
    for nivel, frequencia in enumerate(histograma):
        acumulado += frequencia
        tabela[nivel] = round(255 * acumulado / total)
    return ImagemCinza(
        imagem.largura,
        imagem.altura,
        [tabela[valor] for valor in imagem.dados],
    )
