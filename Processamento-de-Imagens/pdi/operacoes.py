"""Operações aritméticas e lógicas pixel a pixel."""

from __future__ import annotations

from .modelo import ImagemCinza, limitar, mesmas_dimensoes, nova_imagem


OPERACOES = {
    "soma": "Soma",
    "subtracao": "Subtração",
    "multiplicacao": "Multiplicação normalizada",
    "divisao": "Divisão normalizada",
    "or": "OR bit a bit",
    "and": "AND bit a bit",
    "xor": "XOR bit a bit",
}


def operar(a: ImagemCinza, b: ImagemCinza, operacao: str) -> ImagemCinza:
    if not mesmas_dimensoes(a, b):
        raise ValueError("As duas imagens devem ter as mesmas dimensões")
    saida = nova_imagem(a.largura, a.altura)
    for indice, (valor_a, valor_b) in enumerate(zip(a.dados, b.dados)):
        if operacao == "soma":
            valor = valor_a + valor_b
        elif operacao == "subtracao":
            valor = valor_a - valor_b
        elif operacao == "multiplicacao":
            valor = valor_a * valor_b / 255
        elif operacao == "divisao":
            valor = (valor_a / valor_b) * 255 if valor_b else (255 if valor_a else 0)
        elif operacao == "or":
            valor = valor_a | valor_b
        elif operacao == "and":
            valor = valor_a & valor_b
        elif operacao == "xor":
            valor = valor_a ^ valor_b
        else:
            raise ValueError(f"Operação desconhecida: {operacao}")
        # A aula 8 permite truncar underflow e overflow para a faixa de 8 bits.
        saida.dados[indice] = limitar(valor)
    return saida
