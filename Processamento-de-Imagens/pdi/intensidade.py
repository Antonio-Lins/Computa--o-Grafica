"""Transformações ponto a ponto definidas na questão 3."""

from __future__ import annotations

import math

from .modelo import ImagemCinza, limitar, nova_imagem


TRANSFORMACOES = {
    "negativo": "Negativo: s = 255 - r",
    "gamma": "Gamma: s = r^γ, c = 1",
    "logaritmica": "Logarítmica: s = a·log(r + 1)",
    "sigmoide": "ITF sigmoide geral",
    "faixa_dinamica": "Faixa dinâmica",
    "linear": "Linear: s = a·r + b",
}


def negativo(imagem: ImagemCinza) -> ImagemCinza:
    return ImagemCinza(
        imagem.largura, imagem.altura, [255 - valor for valor in imagem.dados]
    )


def gamma(imagem: ImagemCinza, expoente: float) -> ImagemCinza:
    if not 0 <= expoente <= 1:
        raise ValueError("O enunciado exige 0 ≤ γ ≤ 1")
    saida = nova_imagem(imagem.largura, imagem.altura)
    for indice, valor in enumerate(imagem.dados):
        normalizado = valor / 255
        saida.dados[indice] = limitar((normalizado ** expoente) * 255)
    return saida


def logaritmica(imagem: ImagemCinza, a: float) -> ImagemCinza:
    if a < 0:
        raise ValueError("A constante a não pode ser negativa")
    saida = nova_imagem(imagem.largura, imagem.altura)
    for indice, valor in enumerate(imagem.dados):
        saida.dados[indice] = limitar(a * math.log(valor + 1))
    return saida


def sigmoide(imagem: ImagemCinza, centro: float, sigma: float) -> ImagemCinza:
    """S(r) = 255 / (1 + exp(-(r-w)/sigma)), conforme a aula 9."""
    if sigma <= 0:
        raise ValueError("A largura σ deve ser positiva")
    saida = nova_imagem(imagem.largura, imagem.altura)
    for indice, valor in enumerate(imagem.dados):
        expoente = -(valor - centro) / sigma
        if expoente > 700:
            transformado = 0
        elif expoente < -700:
            transformado = 255
        else:
            transformado = 255 / (1 + math.exp(expoente))
        saida.dados[indice] = limitar(transformado)
    return saida


def faixa_dinamica(imagem: ImagemCinza, faixa_destino: float) -> ImagemCinza:
    if not 0 < faixa_destino <= 255:
        raise ValueError("w_target deve estar no intervalo (0, 255]")
    minimo, maximo = min(imagem.dados), max(imagem.dados)
    saida = nova_imagem(imagem.largura, imagem.altura)
    if minimo == maximo:
        return saida
    amplitude = maximo - minimo
    for indice, valor in enumerate(imagem.dados):
        saida.dados[indice] = limitar((valor - minimo) * faixa_destino / amplitude)
    return saida


def linear(imagem: ImagemCinza, a: float, b: float) -> ImagemCinza:
    saida = nova_imagem(imagem.largura, imagem.altura)
    saida.dados = [limitar(a * valor + b) for valor in imagem.dados]
    return saida


def aplicar_transformacao(
    imagem: ImagemCinza, chave: str, parametro_1: float = 0, parametro_2: float = 0
) -> ImagemCinza:
    if chave == "negativo":
        return negativo(imagem)
    if chave == "gamma":
        return gamma(imagem, parametro_1)
    if chave == "logaritmica":
        return logaritmica(imagem, parametro_1)
    if chave == "sigmoide":
        return sigmoide(imagem, parametro_1, parametro_2)
    if chave == "faixa_dinamica":
        return faixa_dinamica(imagem, parametro_1)
    if chave == "linear":
        return linear(imagem, parametro_1, parametro_2)
    raise ValueError(f"Transformação desconhecida: {chave}")
