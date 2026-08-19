"""Deformação afim e morfismo dependente do parâmetro de tempo t."""

from __future__ import annotations

from .modelo import ImagemCinza, limitar, nova_imagem

Ponto = tuple[float, float]
Matriz3 = list[list[float]]


def _inversa_3x3(matriz: Matriz3) -> Matriz3:
    (a, b, c), (d, e, f), (g, h, i) = matriz
    determinante = (
        a * (e * i - f * h)
        - b * (d * i - f * g)
        + c * (d * h - e * g)
    )
    if abs(determinante) < 1e-12:
        raise ValueError("Os três pontos de controle não podem ser colineares")
    inv = 1 / determinante
    return [
        [(e * i - f * h) * inv, (c * h - b * i) * inv, (b * f - c * e) * inv],
        [(f * g - d * i) * inv, (a * i - c * g) * inv, (c * d - a * f) * inv],
        [(d * h - e * g) * inv, (b * g - a * h) * inv, (a * e - b * d) * inv],
    ]


def _aplicar(matriz: Matriz3, x: float, y: float) -> Ponto:
    return (
        matriz[0][0] * x + matriz[0][1] * y + matriz[0][2],
        matriz[1][0] * x + matriz[1][1] * y + matriz[1][2],
    )


def _produto_matriz_vetor(matriz: Matriz3, vetor: list[float]) -> list[float]:
    return [sum(a * b for a, b in zip(linha, vetor)) for linha in matriz]


def transformacao_afim(origem: list[Ponto], destino: list[Ponto]) -> Matriz3:
    if len(origem) != 3 or len(destino) != 3:
        raise ValueError("O morfismo usa exatamente três pontos em cada imagem")
    sistema = [[x, y, 1.0] for x, y in origem]
    inversa = _inversa_3x3(sistema)
    coeficientes_x = _produto_matriz_vetor(inversa, [p[0] for p in destino])
    coeficientes_y = _produto_matriz_vetor(inversa, [p[1] for p in destino])
    return [coeficientes_x, coeficientes_y, [0.0, 0.0, 1.0]]


def pontos_padrao(largura: int, altura: int) -> list[Ponto]:
    return [
        (largura * 0.35, altura * 0.35),
        (largura * 0.65, altura * 0.35),
        (largura * 0.50, altura * 0.70),
    ]


def interpolar_pontos(a: list[Ponto], b: list[Ponto], t: float) -> list[Ponto]:
    return [
        (xa + (xb - xa) * t, ya + (yb - ya) * t)
        for (xa, ya), (xb, yb) in zip(a, b)
    ]


def redimensionar(
    imagem: ImagemCinza, largura: int, altura: int
) -> ImagemCinza:
    saida = nova_imagem(largura, altura)
    for y in range(altura):
        origem_y = min(imagem.altura - 1, int((y + 0.5) * imagem.altura / altura))
        for x in range(largura):
            origem_x = min(imagem.largura - 1, int((x + 0.5) * imagem.largura / largura))
            saida.definir(x, y, imagem.dados[origem_y * imagem.largura + origem_x])
    return saida


def reduzir_para_limite(imagem: ImagemCinza, maior_lado: int = 360) -> ImagemCinza:
    """Cria uma cópia menor para manter a animação interativa."""
    if maior_lado <= 0:
        raise ValueError("O limite da imagem deve ser positivo")
    atual = max(imagem.largura, imagem.altura)
    if atual <= maior_lado:
        return imagem.copiar()
    escala = maior_lado / atual
    largura = max(1, round(imagem.largura * escala))
    altura = max(1, round(imagem.altura * escala))
    return redimensionar(imagem, largura, altura)


def misturar(
    imagem_a: ImagemCinza, imagem_b: ImagemCinza, t: float
) -> ImagemCinza:
    if not 0 <= t <= 1:
        raise ValueError("O tempo t deve estar entre 0 e 1")
    if imagem_b.largura != imagem_a.largura or imagem_b.altura != imagem_a.altura:
        imagem_b = redimensionar(imagem_b, imagem_a.largura, imagem_a.altura)
    dados = [
        limitar((1 - t) * valor_a + t * valor_b)
        for valor_a, valor_b in zip(imagem_a.dados, imagem_b.dados)
    ]
    return ImagemCinza(imagem_a.largura, imagem_a.altura, dados)


def deformar(
    imagem: ImagemCinza,
    pontos_origem: list[Ponto],
    pontos_destino: list[Ponto],
) -> ImagemCinza:
    direta = transformacao_afim(pontos_origem, pontos_destino)
    inversa = _inversa_3x3(direta)
    saida = nova_imagem(imagem.largura, imagem.altura)
    for y in range(saida.altura):
        for x in range(saida.largura):
            origem_x, origem_y = _aplicar(inversa, x, y)
            coluna, linha = round(origem_x), round(origem_y)
            if 0 <= coluna < imagem.largura and 0 <= linha < imagem.altura:
                valor = imagem.dados[linha * imagem.largura + coluna]
            else:
                # Mantém a borda original quando a transformação sai da imagem.
                valor = imagem.dados[y * imagem.largura + x]
            saida.definir(x, y, valor)
    return saida


def morfismo(
    imagem_a: ImagemCinza,
    imagem_b: ImagemCinza,
    pontos_a: list[Ponto],
    pontos_b: list[Ponto],
    t: float,
) -> ImagemCinza:
    if not 0 <= t <= 1:
        raise ValueError("O tempo t deve estar entre 0 e 1")

    # A segunda imagem é ajustada manualmente às dimensões da primeira.
    if imagem_b.largura != imagem_a.largura or imagem_b.altura != imagem_a.altura:
        escala_x = imagem_a.largura / imagem_b.largura
        escala_y = imagem_a.altura / imagem_b.altura
        imagem_b = redimensionar(imagem_b, imagem_a.largura, imagem_a.altura)
        pontos_b = [(x * escala_x, y * escala_y) for x, y in pontos_b]

    # Sem alinhamento manual não há deformação: basta interpolar as intensidades.
    # Esse é o caminho usado na animação padrão e evita duas varreduras desnecessárias.
    coincidem = all(
        abs(xa - xb) < 1e-9 and abs(ya - yb) < 1e-9
        for (xa, ya), (xb, yb) in zip(pontos_a, pontos_b)
    )
    if coincidem:
        return misturar(imagem_a, imagem_b, t)

    pontos_t = interpolar_pontos(pontos_a, pontos_b, t)
    deformada_a = deformar(imagem_a, pontos_a, pontos_t)
    deformada_b = deformar(imagem_b, pontos_b, pontos_t)
    dados = [
        limitar((1 - t) * valor_a + t * valor_b)
        for valor_a, valor_b in zip(deformada_a.dados, deformada_b.dados)
    ]
    return ImagemCinza(imagem_a.largura, imagem_a.altura, dados)
