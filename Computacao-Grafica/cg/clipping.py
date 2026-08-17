# Algoritmos de recorte de retas e polígonos.

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from .coordenadas import Retangulo

Ponto = tuple[float, float]
Poligono = list[Ponto]
EPSILON = 1e-9

# Códigos usados na aula G5:
# acima=0010, abaixo=0001, direita=0100 e esquerda=1000.
ACIMA = 0b0010
ABAIXO = 0b0001
DIREITA = 0b0100
ESQUERDA = 0b1000


# Código de região usado pelo Cohen-Sutherland.
def codigo_regiao(ponto: Ponto, janela: Retangulo) -> int:
    x, y = ponto
    codigo = 0
    if y > janela.ymax:
        codigo |= ACIMA
    elif y < janela.ymin:
        codigo |= ABAIXO
    if x > janela.xmax:
        codigo |= DIREITA
    elif x < janela.xmin:
        codigo |= ESQUERDA
    return codigo


# Recorta um segmento em uma janela retangular.
# Retorna os novos pontos ou None quando a reta é rejeitada.
def cohen_sutherland(
    p1: Ponto, p2: Ponto, janela: Retangulo
) -> tuple[Ponto, Ponto] | None:
    x1, y1 = map(float, p1)
    x2, y2 = map(float, p2)

    while True:
        codigo_1 = codigo_regiao((x1, y1), janela)
        codigo_2 = codigo_regiao((x2, y2), janela)

        if not (codigo_1 | codigo_2):
            return (x1, y1), (x2, y2)
        if codigo_1 & codigo_2:
            return None

        codigo_fora = codigo_1 or codigo_2
        if codigo_fora & ACIMA:
            if abs(y2 - y1) < EPSILON:
                return None
            x = x1 + (x2 - x1) * (janela.ymax - y1) / (y2 - y1)
            y = janela.ymax
        elif codigo_fora & ABAIXO:
            if abs(y2 - y1) < EPSILON:
                return None
            x = x1 + (x2 - x1) * (janela.ymin - y1) / (y2 - y1)
            y = janela.ymin
        elif codigo_fora & DIREITA:
            if abs(x2 - x1) < EPSILON:
                return None
            y = y1 + (y2 - y1) * (janela.xmax - x1) / (x2 - x1)
            x = janela.xmax
        else:  # ESQUERDA
            if abs(x2 - x1) < EPSILON:
                return None
            y = y1 + (y2 - y1) * (janela.xmin - x1) / (x2 - x1)
            x = janela.xmin

        if codigo_fora == codigo_1:
            x1, y1 = x, y
        else:
            x2, y2 = x, y


def _area_assinada(poligono: Iterable[Ponto]) -> float:
    pontos = list(poligono)
    return 0.5 * sum(
        x1 * y2 - x2 * y1
        for (x1, y1), (x2, y2) in zip(pontos, pontos[1:] + pontos[:1])
    )


# Produto vetorial (B-A) x (C-A).
def _cruzamento(a: Ponto, b: Ponto, c: Ponto) -> float:
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _intersecao_retas(p1: Ponto, p2: Ponto, a: Ponto, b: Ponto) -> Ponto:
    direcao_1 = (p2[0] - p1[0], p2[1] - p1[1])
    direcao_2 = (b[0] - a[0], b[1] - a[1])
    denominador = direcao_1[0] * direcao_2[1] - direcao_1[1] * direcao_2[0]
    if abs(denominador) < EPSILON:
        # Evita divisão por um valor muito próximo de zero.
        return p2
    ap = (a[0] - p1[0], a[1] - p1[1])
    t = (ap[0] * direcao_2[1] - ap[1] * direcao_2[0]) / denominador
    return p1[0] + t * direcao_1[0], p1[1] + t * direcao_1[1]


# Recorta um polígono usando um recortador convexo.
def sutherland_hodgman(
    sujeito: Iterable[Ponto], recortador: Iterable[Ponto]
) -> Poligono:
    saida = list(sujeito)
    clip = list(recortador)
    if len(saida) < 3 or len(clip) < 3:
        return []

    orientacao = 1 if _area_assinada(clip) >= 0 else -1
    for a, b in zip(clip, clip[1:] + clip[:1]):
        entrada = saida
        saida = []
        if not entrada:
            break

        anterior = entrada[-1]
        anterior_dentro = orientacao * _cruzamento(a, b, anterior) >= -EPSILON
        for atual in entrada:
            atual_dentro = orientacao * _cruzamento(a, b, atual) >= -EPSILON
            if atual_dentro:
                if not anterior_dentro:
                    saida.append(_intersecao_retas(anterior, atual, a, b))
                saida.append(atual)
            elif anterior_dentro:
                saida.append(_intersecao_retas(anterior, atual, a, b))
            anterior = atual
            anterior_dentro = atual_dentro
    return _remover_repetidos(saida)


# Cria um polígono com os quatro cantos da janela.
def poligono_retangulo(janela: Retangulo) -> Poligono:
    return [
        (janela.xmin, janela.ymin),
        (janela.xmax, janela.ymin),
        (janela.xmax, janela.ymax),
        (janela.xmin, janela.ymax),
    ]


# Teste par-ímpar. Um ponto na borda também conta como interno.
def ponto_no_poligono(ponto: Ponto, poligono: Iterable[Ponto]) -> bool:
    x, y = ponto
    vertices = list(poligono)
    dentro = False
    for a, b in zip(vertices, vertices[1:] + vertices[:1]):
        cruz = _cruzamento(a, b, ponto)
        if (
            abs(cruz) <= EPSILON
            and min(a[0], b[0]) - EPSILON <= x <= max(a[0], b[0]) + EPSILON
            and min(a[1], b[1]) - EPSILON <= y <= max(a[1], b[1]) + EPSILON
        ):
            return True
        if (a[1] > y) != (b[1] > y):
            x_intersecao = a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1])
            if x < x_intersecao:
                dentro = not dentro
    return dentro


def _poligono_contido(interno: Poligono, externo: Poligono) -> bool:
    return bool(interno) and all(
        ponto_no_poligono(ponto, externo) for ponto in interno
    )


@dataclass
class _No:
    ponto: Ponto
    intersecao: bool = False
    alpha: float = 0.0
    entrada: bool = False
    visitado: bool = False
    vizinho: "_No | None" = None
    proximo: "_No | None" = None
    anterior: "_No | None" = None


def _normalizar_ccw(poligono: Iterable[Ponto]) -> Poligono:
    pontos = _remover_repetidos(list(poligono))
    if _area_assinada(pontos) < 0:
        pontos.reverse()
    return pontos


def _criar_anel(pontos: Poligono) -> list[_No]:
    nos = [_No((float(x), float(y))) for x, y in pontos]
    for indice, no in enumerate(nos):
        no.proximo = nos[(indice + 1) % len(nos)]
        no.anterior = nos[(indice - 1) % len(nos)]
    return nos


def _intersecao_segmentos(
    p: Ponto, p2: Ponto, q: Ponto, q2: Ponto
) -> tuple[float, float, Ponto] | None:
    r = (p2[0] - p[0], p2[1] - p[1])
    s = (q2[0] - q[0], q2[1] - q[1])
    denominador = r[0] * s[1] - r[1] * s[0]
    if abs(denominador) <= EPSILON:
        return None
    qp = (q[0] - p[0], q[1] - p[1])
    t = (qp[0] * s[1] - qp[1] * s[0]) / denominador
    u = (qp[0] * r[1] - qp[1] * r[0]) / denominador
    if -EPSILON <= t <= 1 + EPSILON and -EPSILON <= u <= 1 + EPSILON:
        t = min(1.0, max(0.0, t))
        u = min(1.0, max(0.0, u))
        return t, u, (p[0] + t * r[0], p[1] + t * r[1])
    return None


def _inserir_depois(base: _No, novos: list[_No]) -> None:
    seguinte = base.proximo
    atual = base
    for novo in novos:
        atual.proximo = novo
        novo.anterior = atual
        atual = novo
    atual.proximo = seguinte
    if seguinte is not None:
        seguinte.anterior = atual


def _todos_os_nos(inicio: _No) -> list[_No]:
    resultado = [inicio]
    atual = inicio.proximo
    while atual is not None and atual is not inicio:
        resultado.append(atual)
        atual = atual.proximo
    return resultado


def _ponto_apos(no: _No) -> Ponto:
    seguinte = no.proximo
    while seguinte is not None and seguinte.intersecao and seguinte is not no:
        seguinte = seguinte.proximo
    if seguinte is None:
        return no.ponto
    return (
        no.ponto[0] + (seguinte.ponto[0] - no.ponto[0]) * 1e-7,
        no.ponto[1] + (seguinte.ponto[1] - no.ponto[1]) * 1e-7,
    )


# Weiler-Atherton com listas ligadas de interseções.
# Pode retornar mais de um polígono.
def weiler_atherton(
    sujeito: Iterable[Ponto], recortador: Iterable[Ponto]
) -> list[Poligono]:
    assunto = _normalizar_ccw(sujeito)
    clip = _normalizar_ccw(recortador)
    if len(assunto) < 3 or len(clip) < 3:
        return []

    nos_assunto = _criar_anel(assunto)
    nos_clip = _criar_anel(clip)
    insercoes_assunto: list[list[_No]] = [[] for _ in nos_assunto]
    insercoes_clip: list[list[_No]] = [[] for _ in nos_clip]
    pares_por_ponto: dict[tuple[int, int], tuple[_No, _No]] = {}

    for i, no_a in enumerate(nos_assunto):
        a1 = no_a.ponto
        a2 = nos_assunto[(i + 1) % len(nos_assunto)].ponto
        for j, no_c in enumerate(nos_clip):
            c1 = no_c.ponto
            c2 = nos_clip[(j + 1) % len(nos_clip)].ponto
            resultado = _intersecao_segmentos(a1, a2, c1, c2)
            if resultado is None:
                continue
            alpha_a, alpha_c, ponto = resultado
            chave = (round(ponto[0] / EPSILON), round(ponto[1] / EPSILON))
            if chave in pares_por_ponto:
                continue
            inter_a = _No(ponto, intersecao=True, alpha=alpha_a)
            inter_c = _No(ponto, intersecao=True, alpha=alpha_c)
            inter_a.vizinho = inter_c
            inter_c.vizinho = inter_a
            pares_por_ponto[chave] = (inter_a, inter_c)
            insercoes_assunto[i].append(inter_a)
            insercoes_clip[j].append(inter_c)

    if not pares_por_ponto:
        if _poligono_contido(assunto, clip):
            return [assunto]
        if _poligono_contido(clip, assunto):
            return [clip]
        return []

    for base, novos in zip(nos_assunto, insercoes_assunto):
        _inserir_depois(base, sorted(novos, key=lambda no: no.alpha))
    for base, novos in zip(nos_clip, insercoes_clip):
        _inserir_depois(base, sorted(novos, key=lambda no: no.alpha))

    intersecoes_assunto = [
        no for no in _todos_os_nos(nos_assunto[0]) if no.intersecao
    ]
    for no in intersecoes_assunto:
        no.entrada = ponto_no_poligono(_ponto_apos(no), clip)

    saidas: list[Poligono] = []
    for inicio in intersecoes_assunto:
        if not inicio.entrada or inicio.visitado:
            continue

        contorno: Poligono = []
        atual = inicio
        no_assunto = True
        fechado = False
        estados_visitados: set[tuple[int, bool]] = set()
        limite = (len(assunto) + len(clip) + 2 * len(intersecoes_assunto)) * 4

        for _ in range(limite):
            estado_percurso = (id(atual), no_assunto)
            if estado_percurso in estados_visitados:
                fechado = atual is inicio and no_assunto
                break
            estados_visitados.add(estado_percurso)

            if not contorno or _distancia2(contorno[-1], atual.ponto) > EPSILON**2:
                contorno.append(atual.ponto)
            if atual.intersecao:
                atual.visitado = True
                if atual.vizinho is not None:
                    atual.vizinho.visitado = True

                if no_assunto and not atual.entrada:
                    atual = atual.vizinho  # type: ignore[assignment]
                    no_assunto = False
                elif not no_assunto and atual.vizinho is not None:
                    correspondente = atual.vizinho
                    if correspondente.entrada:
                        if correspondente is inicio:
                            fechado = True
                            break
                        atual = correspondente
                        no_assunto = True

            if atual.proximo is None:
                break
            atual = atual.proximo
        contorno = _remover_repetidos(contorno)
        contorno_dentro = all(
            ponto_no_poligono(ponto, assunto)
            and ponto_no_poligono(ponto, clip)
            for ponto in contorno
        )
        if (
            fechado
            and contorno_dentro
            and len(contorno) >= 3
            and abs(_area_assinada(contorno)) > EPSILON
        ):
            saidas.append(contorno)

    # Se só houve contato na borda, verifica se um polígono contém o outro.
    if not saidas:
        if _poligono_contido(assunto, clip):
            return [assunto]
        if _poligono_contido(clip, assunto):
            return [clip]
    return saidas


def _distancia2(a: Ponto, b: Ponto) -> float:
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2


def _remover_repetidos(pontos: Poligono) -> Poligono:
    resultado: Poligono = []
    for ponto in pontos:
        ponto_float = (float(ponto[0]), float(ponto[1]))
        if not resultado or _distancia2(resultado[-1], ponto_float) > EPSILON**2:
            resultado.append(ponto_float)
    if len(resultado) > 1 and _distancia2(resultado[0], resultado[-1]) <= EPSILON**2:
        resultado.pop()
    return resultado
