# Conversões entre mundo, NDC, viewport e tela.

from __future__ import annotations

from dataclasses import dataclass

Ponto = tuple[float, float]


@dataclass(frozen=True)
class Retangulo:
    xmin: float
    ymin: float
    xmax: float
    ymax: float

    def __post_init__(self) -> None:
        if self.xmax <= self.xmin or self.ymax <= self.ymin:
            raise ValueError("O retângulo deve ter largura e altura positivas")

    @property
    def largura(self) -> float:
        return self.xmax - self.xmin

    @property
    def altura(self) -> float:
        return self.ymax - self.ymin

    def contem(self, ponto: Ponto, tolerancia: float = 1e-9) -> bool:
        x, y = ponto
        return (
            self.xmin - tolerancia <= x <= self.xmax + tolerancia
            and self.ymin - tolerancia <= y <= self.ymax + tolerancia
        )


# Converte uma coordenada do mundo para NDC no intervalo de 0 a 1.
def mundo_para_ndc(ponto: Ponto, janela: Retangulo) -> Ponto:
    x, y = ponto
    return (
        (x - janela.xmin) / janela.largura,
        (y - janela.ymin) / janela.altura,
    )


# Converte uma coordenada NDC para a viewport.
def ndc_para_viewport(
    ponto: Ponto, viewport: Retangulo, *, inverter_y: bool = False
) -> Ponto:
    x_ndc, y_ndc = ponto
    x = viewport.xmin + x_ndc * viewport.largura
    if inverter_y:
        y = viewport.ymax - y_ndc * viewport.altura
    else:
        y = viewport.ymin + y_ndc * viewport.altura
    return x, y


# Faz a conversão Mundo -> NDC -> Viewport.
def mundo_para_viewport(
    ponto: Ponto,
    janela: Retangulo,
    viewport: Retangulo,
    *,
    inverter_y: bool = False,
) -> Ponto:
    return ndc_para_viewport(
        mundo_para_ndc(ponto, janela), viewport, inverter_y=inverter_y
    )


# Leva um pixel da tela para o plano cartesiano centrado.
def ponto_tela_para_cartesiano(
    ponto: Ponto, largura: int, altura: int
) -> Ponto:
    x, y = ponto
    return x - largura / 2, altura / 2 - y


# Leva um ponto cartesiano para as coordenadas da tela.
def ponto_cartesiano_para_tela(
    ponto: Ponto, largura: int, altura: int
) -> tuple[int, int]:
    x, y = ponto
    return round(largura / 2 + x), round(altura / 2 - y)
