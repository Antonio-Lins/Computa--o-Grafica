"""Morfologia binária e em nível de cinza baseada na aula 10."""

from __future__ import annotations

from .modelo import ImagemCinza, limitar, nova_imagem

PRETO = 0
BRANCO = 255

ELEMENTOS = {
    "quadrado_3": "Quadrado 3×3",
    "cruz_3": "Cruz 3×3",
    "quadrado_5": "Quadrado 5×5",
}

OPERACOES_COMUNS = {
    "dilatacao": "Dilatação",
    "erosao": "Erosão",
    "abertura": "Abertura",
    "fechamento": "Fechamento",
    "fronteira_interna": "Fronteira interna",
    "fronteira_externa": "Fronteira externa",
    "gradiente": "Gradiente morfológico",
    "top_hat": "Top-hat",
    "bottom_hat": "Bottom-hat",
}
OPERACOES_BINARIAS = {
    **OPERACOES_COMUNS,
    "hit_or_miss": "Hit-or-miss (acerto ou erro)",
}
OPERACOES_CINZA = OPERACOES_COMUNS


def elemento_estruturante(chave: str) -> list[tuple[int, int]]:
    if chave == "cruz_3":
        return [(-1, 0), (0, -1), (0, 0), (0, 1), (1, 0)]
    if chave == "quadrado_5":
        return [(dx, dy) for dy in range(-2, 3) for dx in range(-2, 3)]
    if chave == "quadrado_3":
        return [(dx, dy) for dy in range(-1, 2) for dx in range(-1, 2)]
    raise ValueError(f"Elemento estruturante desconhecido: {chave}")


def binarizar(imagem: ImagemCinza, limiar: int = 128) -> ImagemCinza:
    if not 0 <= limiar <= 255:
        raise ValueError("O limiar deve estar entre 0 e 255")
    # A aula representa o conjunto da imagem pelos pixels pretos.
    dados = [PRETO if valor <= limiar else BRANCO for valor in imagem.dados]
    return ImagemCinza(imagem.largura, imagem.altura, dados)


def _pixel_binario(imagem: ImagemCinza, x: int, y: int) -> int:
    if 0 <= x < imagem.largura and 0 <= y < imagem.altura:
        return imagem.dados[y * imagem.largura + x]
    return BRANCO


def dilatacao_binaria(
    imagem: ImagemCinza, elemento: list[tuple[int, int]]
) -> ImagemCinza:
    saida = nova_imagem(imagem.largura, imagem.altura, BRANCO)
    for y in range(imagem.altura):
        for x in range(imagem.largura):
            if any(_pixel_binario(imagem, x - dx, y - dy) == PRETO for dx, dy in elemento):
                saida.definir(x, y, PRETO)
    return saida


def erosao_binaria(
    imagem: ImagemCinza, elemento: list[tuple[int, int]]
) -> ImagemCinza:
    saida = nova_imagem(imagem.largura, imagem.altura, BRANCO)
    for y in range(imagem.altura):
        for x in range(imagem.largura):
            if all(_pixel_binario(imagem, x + dx, y + dy) == PRETO for dx, dy in elemento):
                saida.definir(x, y, PRETO)
    return saida


def abertura_binaria(
    imagem: ImagemCinza, elemento: list[tuple[int, int]]
) -> ImagemCinza:
    return dilatacao_binaria(erosao_binaria(imagem, elemento), elemento)


def fechamento_binario(
    imagem: ImagemCinza, elemento: list[tuple[int, int]]
) -> ImagemCinza:
    return erosao_binaria(dilatacao_binaria(imagem, elemento), elemento)


def diferenca_binaria(a: ImagemCinza, b: ImagemCinza) -> ImagemCinza:
    dados = [
        PRETO if va == PRETO and vb == BRANCO else BRANCO
        for va, vb in zip(a.dados, b.dados)
    ]
    return ImagemCinza(a.largura, a.altura, dados)


def hit_or_miss_binario(
    imagem: ImagemCinza, elemento: list[tuple[int, int]]
) -> ImagemCinza:
    primeiro_plano = set(elemento)
    raio = max(max(abs(dx), abs(dy)) for dx, dy in elemento)
    janela = {
        (dx, dy)
        for dy in range(-raio, raio + 1)
        for dx in range(-raio, raio + 1)
    }
    fundo = janela - primeiro_plano
    if not fundo:
        raio += 1
        fundo = {
            (dx, dy)
            for dy in range(-raio, raio + 1)
            for dx in range(-raio, raio + 1)
            if max(abs(dx), abs(dy)) == raio
        }
    saida = nova_imagem(imagem.largura, imagem.altura, BRANCO)
    for y in range(imagem.altura):
        for x in range(imagem.largura):
            acerto = all(
                _pixel_binario(imagem, x + dx, y + dy) == PRETO
                for dx, dy in primeiro_plano
            )
            erro = all(
                _pixel_binario(imagem, x + dx, y + dy) == BRANCO
                for dx, dy in fundo
            )
            if acerto and erro:
                saida.definir(x, y, PRETO)
    return saida


def dilatacao_cinza(
    imagem: ImagemCinza, elemento: list[tuple[int, int]]
) -> ImagemCinza:
    saida = nova_imagem(imagem.largura, imagem.altura)
    for y in range(imagem.altura):
        for x in range(imagem.largura):
            saida.definir(
                x, y, max(imagem.obter(x - dx, y - dy) for dx, dy in elemento)
            )
    return saida


def erosao_cinza(
    imagem: ImagemCinza, elemento: list[tuple[int, int]]
) -> ImagemCinza:
    saida = nova_imagem(imagem.largura, imagem.altura)
    for y in range(imagem.altura):
        for x in range(imagem.largura):
            saida.definir(
                x, y, min(imagem.obter(x + dx, y + dy) for dx, dy in elemento)
            )
    return saida


def abertura_cinza(
    imagem: ImagemCinza, elemento: list[tuple[int, int]]
) -> ImagemCinza:
    return erosao_cinza(dilatacao_cinza(imagem, elemento), elemento)


def fechamento_cinza(
    imagem: ImagemCinza, elemento: list[tuple[int, int]]
) -> ImagemCinza:
    return dilatacao_cinza(erosao_cinza(imagem, elemento), elemento)


def subtrair_cinza(a: ImagemCinza, b: ImagemCinza) -> ImagemCinza:
    return ImagemCinza(
        a.largura,
        a.altura,
        [limitar(va - vb) for va, vb in zip(a.dados, b.dados)],
    )


def aplicar_morfologia(
    imagem: ImagemCinza,
    tipo: str,
    chave_elemento: str,
    operacao: str,
    limiar: int = 128,
) -> ImagemCinza:
    elemento = elemento_estruturante(chave_elemento)
    if tipo == "binaria":
        base = binarizar(imagem, limiar)
        if operacao == "hit_or_miss":
            return hit_or_miss_binario(base, elemento)
        dilatar, erodir = dilatacao_binaria, erosao_binaria
        abrir, fechar = abertura_binaria, fechamento_binario
        subtrair = diferenca_binaria
    elif tipo == "cinza":
        if operacao == "hit_or_miss":
            raise ValueError("Na aula 10, hit-or-miss é definido para imagens binárias")
        base = imagem
        dilatar, erodir = dilatacao_cinza, erosao_cinza
        abrir, fechar = abertura_cinza, fechamento_cinza
        subtrair = subtrair_cinza
    else:
        raise ValueError("O tipo deve ser 'binaria' ou 'cinza'")

    if operacao == "dilatacao":
        return dilatar(base, elemento)
    if operacao == "erosao":
        return erodir(base, elemento)
    if operacao == "abertura":
        return abrir(base, elemento)
    if operacao == "fechamento":
        return fechar(base, elemento)
    if operacao == "fronteira_interna":
        return subtrair(base, erodir(base, elemento))
    if operacao == "fronteira_externa":
        return subtrair(dilatar(base, elemento), base)
    if operacao == "gradiente":
        return subtrair(dilatar(base, elemento), erodir(base, elemento))
    if operacao == "top_hat":
        return subtrair(base, abrir(base, elemento))
    if operacao == "bottom_hat":
        return subtrair(fechar(base, elemento), base)
    raise ValueError(f"Operação morfológica desconhecida: {operacao}")
