# Interface Pygame do projeto.

from __future__ import annotations

import math
from collections.abc import Iterable, Sequence
from pathlib import Path

import pygame

from . import bezier, circunferencias, conicas, elipse, retas
from .clipping import (
    codigo_regiao,
    cohen_sutherland,
    poligono_retangulo,
    sutherland_hodgman,
    weiler_atherton,
)
from .coordenadas import Retangulo, mundo_para_viewport
from .matrizes import Matriz, identidade
from .projecoes import cubo, projetar_pontos
from .transformacoes2d import (
    aplicar_ponto as aplicar_ponto_2d,
    aplicar_pontos as aplicar_pontos_2d,
    cisalhamento as cisalhamento_2d,
    compor_transformacoes as compor_2d,
    em_torno_de as em_torno_de_2d,
    escala as escala_2d,
    reflexao as reflexao_2d,
    rotacao as rotacao_2d,
    translacao as translacao_2d,
)
from .transformacoes3d import (
    aplicar_ponto as aplicar_ponto_3d,
    aplicar_pontos as aplicar_pontos_3d,
    cisalhamento as cisalhamento_3d,
    compor_transformacoes as compor_3d,
    em_torno_de as em_torno_de_3d,
    escala as escala_3d,
    reflexao as reflexao_3d,
    rotacao_x,
    rotacao_y,
    rotacao_z,
    translacao as translacao_3d,
)
from .transformacoes_imagem import (
    caractere_binario_padrao,
    carregar_pbm,
    carregar_pgm,
    matriz_cisalhamento,
    matriz_escala,
    matriz_reflexao_horizontal,
    matriz_reflexao_vertical,
    matriz_rotacao_centro,
    matriz_translacao,
    transformar,
)

Ponto = tuple[float, float]
Cor = tuple[int, int, int]

LARGURA = 1200
ALTURA = 760
FUNDO = (247, 249, 252)
PAINEL = (255, 255, 255)
PAINEL_CLARO = (226, 232, 240)
TEXTO = (27, 36, 50)
TEXTO_FRACO = (78, 91, 110)
AZUL = (25, 105, 190)
CIANO = (0, 126, 135)
VERDE = (20, 135, 75)
AMARELO = (150, 95, 0)
VERMELHO = (190, 45, 60)
CINZA = (145, 157, 175)
REFERENCIAS_REFLEXAO_2D = ("x", "y", "origem", "y=x")
PLANOS_REFLEXAO_3D = ("xy", "yz", "xz")
OBJETO_2D = [(18, 12), (55, 12), (68, 35), (42, 58), (12, 38)]
CENTRO_OBJETO_2D = (40.0, 35.0)
ORIGEM_CUBO = (18.0, 8.0, 12.0)
TAMANHO_CUBO = 42.0
CENTRO_CUBO = tuple(valor + TAMANHO_CUBO / 2 for valor in ORIGEM_CUBO)
ARQUIVOS_PGM = ("Airplane.pgm", "lena.pgm", "Lenag.pgm", "Lenasalp.pgm")
JANELA_COHEN = Retangulo(0.0, 0.0, 200.0, 200.0)
COMPRIMENTO_LINHA_COHEN = 330.0


class Aplicacao:
    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption("Projeto de Computação Gráfica — Unidade I")
        self.tela = pygame.display.set_mode((LARGURA, ALTURA))
        self.relogio = pygame.time.Clock()
        self.fonte = pygame.font.SysFont("Segoe UI", 19)
        self.fonte_pequena = pygame.font.SysFont("Consolas", 15)
        self.fonte_titulo = pygame.font.SysFont("Segoe UI", 30, bold=True)
        self.executando = True
        self.item = 0

        self.primitiva = 0
        self.parametros_item1: list[list[float]] = [
            [-330.0, -170.0, 310.0, 210.0],
            [0.0, 0.0, 300.0, 110.0],
            [0.0, 0.0, 210.0],
            [0.0, 0.0, 210.0],
            [0.0, 0.0, 210.0],
            [0.0, 0.0, 310.0, 190.0],
            [0.0, -210.0, 85.0, 300.0],
            [0.0, 0.0, 85.0, 60.0, 360.0],
        ]
        self.modo_recorte = 0
        self.angulo_linha = 0.0
        self.animando = True

        self.modo_3d = False
        self.selecao_operacao = 0
        self.parametros_2d: list[list[float]] = [
            [12.0, 6.0],
            [15.0],
            [1.2, 1.2],
            [0.2, 0.0],
            [0.0],
        ]
        self.parametros_3d: list[list[float]] = [
            [10.0, 5.0, 3.0],
            [1.15, 1.15, 1.15],
            [15.0],
            [15.0],
            [15.0],
            [0.2, 0.0, 0.0, 0.0, 0.0, 0.0],
            [0.0],
        ]
        self.operacoes_2d: list[tuple[str, Matriz]] = []
        self.operacoes_3d: list[tuple[str, Matriz]] = []
        self.botoes_operacoes: list[tuple[pygame.Rect, int]] = []
        self.campos_parametros: list[tuple[pygame.Rect, int]] = []
        self.botao_adicionar: pygame.Rect | None = None
        self.campo_parametro_ativo: int | None = None
        self.texto_parametro = ""
        self.substituir_parametro = False
        self.erro_parametro = False

        self.operacao_imagem = 0
        self.parametros_imagem: list[list[float]] = [
            [],
            [2.0, 2.0],
            [5.0, 2.5],
            [0.0],
            [0.5, 0.0],
            [30.0],
        ]
        self.botoes_reflexao_imagem: list[tuple[pygame.Rect, int]] = []
        self.botoes_imagens: list[tuple[pygame.Rect, int]] = []
        self.imagens: list[tuple[str, list[list[int]]]] = []
        raiz_projeto = Path(__file__).resolve().parent.parent
        for nome in ARQUIVOS_PGM:
            try:
                self.imagens.append((nome, carregar_pgm(raiz_projeto / "images" / nome)))
            except (OSError, ValueError):
                continue
        if not self.imagens:
            try:
                binaria = carregar_pbm(raiz_projeto / "assets" / "caractere_binario.pbm")
            except (OSError, ValueError):
                binaria = caractere_binario_padrao()
            tons = [[0 if pixel else 255 for pixel in linha] for linha in binaria]
            self.imagens.append(("caractere_binario.pbm", tons))
        self.indice_imagem = 0
        self.imagem = self.imagens[0][1]
        self._cache_imagem_chave: tuple[object, ...] | None = None
        self._cache_imagem_dados: tuple[object, ...] | None = None

        self.controle_bezier: list[Ponto] = [
            (180.0, 560.0),
            (390.0, 190.0),
            (790.0, 650.0),
            (1040.0, 230.0),
        ]
        self.ponto_bezier_selecionado = 0
        self.botoes_bezier: list[tuple[pygame.Rect, int]] = []
        self.ponto_arrastado: int | None = None
        self.segmentos_bezier = 160

    def rodar(self) -> None:
        while self.executando:
            delta = self.relogio.tick(60) / 1000.0
            self._processar_eventos()
            if self.item == 2 and self.modo_recorte == 0 and self.animando:
                # Na tela, aumentar o ângulo faz a linha girar no sentido horário.
                self.angulo_linha = (self.angulo_linha + 32.0 * delta) % 360
            self._desenhar()
            pygame.display.flip()
        pygame.quit()

    # Desenha todas as telas uma vez para verificar se há algum erro.
    def teste_fumaca(self) -> None:
        self.item = 0
        self._desenhar()
        for primitiva in range(8):
            self.item = 1
            self.primitiva = primitiva
            self._desenhar()
        for modo in range(3):
            self.item = 2
            self.modo_recorte = modo
            self._desenhar()
        for modo_3d in (False, True):
            self.item = 3
            self.modo_3d = modo_3d
            quantidade = 7 if modo_3d else 5
            for selecao in range(quantidade):
                self.selecao_operacao = selecao
                self._adicionar_transformacao()
                self._desenhar()
        for indice in range(len(self.imagens)):
            self.item = 4
            self._selecionar_imagem(indice)
            self.operacao_imagem = 0
            self._desenhar()
        self._selecionar_imagem(0)
        for operacao in range(1, 6):
            self.item = 4
            self.operacao_imagem = operacao
            self._desenhar()
        self.item = 5
        self._desenhar()
        pygame.display.flip()
        pygame.quit()

    def _processar_eventos(self) -> None:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                self.executando = False
            elif evento.type == pygame.KEYDOWN:
                self._processar_tecla(evento.key, evento.unicode)
            elif self.item in (1, 4):
                self._processar_mouse_parametros(evento)
            elif self.item == 3:
                self._processar_mouse_transformacoes(evento)
            elif self.item == 5:
                self._processar_mouse(evento)

    def _processar_tecla(self, tecla: int, texto: str = "") -> None:
        if self.item == 0:
            if pygame.K_1 <= tecla <= pygame.K_5:
                self.item = tecla - pygame.K_0
            elif tecla in (pygame.K_ESCAPE, pygame.K_q):
                self.executando = False
            return

        if self.item in (1, 3, 4, 5) and self.campo_parametro_ativo is not None:
            if tecla == pygame.K_ESCAPE:
                self._cancelar_edicao_parametro()
            elif tecla in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self._confirmar_edicao_parametro()
            elif tecla == pygame.K_BACKSPACE:
                if self.substituir_parametro:
                    self.texto_parametro = ""
                    self.substituir_parametro = False
                else:
                    self.texto_parametro = self.texto_parametro[:-1]
                self.erro_parametro = False
            elif texto and texto in "0123456789-.,":
                caractere = "." if texto == "," else texto
                if self.substituir_parametro:
                    self.texto_parametro = "0." if caractere == "." else caractere
                    self.substituir_parametro = False
                elif caractere == "-":
                    if not self.texto_parametro:
                        self.texto_parametro = caractere
                elif caractere == ".":
                    if "." not in self.texto_parametro:
                        self.texto_parametro += caractere
                else:
                    self.texto_parametro += caractere
                self.erro_parametro = False
            return

        if tecla == pygame.K_ESCAPE:
            self._cancelar_edicao_parametro()
            self.item = 0
            self.ponto_arrastado = None
            return

        if self.item == 1:
            if tecla in (pygame.K_RIGHT, pygame.K_d):
                self._cancelar_edicao_parametro()
                self.primitiva = (self.primitiva + 1) % 8
            elif tecla in (pygame.K_LEFT, pygame.K_a):
                self._cancelar_edicao_parametro()
                self.primitiva = (self.primitiva - 1) % 8
        elif self.item == 2:
            if tecla == pygame.K_TAB:
                self.modo_recorte = (self.modo_recorte + 1) % 3
            elif tecla == pygame.K_SPACE:
                self.animando = not self.animando
            elif tecla == pygame.K_r:
                self.angulo_linha = 0.0
        elif self.item == 3:
            self._tecla_transformacoes(tecla)
        elif self.item == 4:
            self._tecla_imagem(tecla)
        elif self.item == 5:
            if tecla == pygame.K_r:
                self._cancelar_edicao_parametro()
                self.controle_bezier = [
                    (180.0, 560.0),
                    (390.0, 190.0),
                    (790.0, 650.0),
                    (1040.0, 230.0),
                ]
            elif tecla in (pygame.K_PLUS, pygame.K_EQUALS, pygame.K_KP_PLUS):
                self.segmentos_bezier = min(500, self.segmentos_bezier + 20)
            elif tecla in (pygame.K_MINUS, pygame.K_KP_MINUS):
                self.segmentos_bezier = max(20, self.segmentos_bezier - 20)

    def _tecla_transformacoes(self, tecla: int) -> None:
        if tecla == pygame.K_TAB:
            self._cancelar_edicao_parametro()
            self.modo_3d = not self.modo_3d
            self.selecao_operacao = 0
            return
        quantidade = 7 if self.modo_3d else 5
        if tecla == pygame.K_RIGHT:
            self._cancelar_edicao_parametro()
            self.selecao_operacao = (self.selecao_operacao + 1) % quantidade
        elif tecla == pygame.K_LEFT:
            self._cancelar_edicao_parametro()
            self.selecao_operacao = (self.selecao_operacao - 1) % quantidade
        elif tecla in (pygame.K_UP, pygame.K_DOWN):
            direcao = 1 if tecla == pygame.K_UP else -1
            self._ajustar_parametro_transformacao(direcao)
        elif tecla in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self._adicionar_transformacao()
        elif tecla == pygame.K_BACKSPACE:
            operacoes = self.operacoes_3d if self.modo_3d else self.operacoes_2d
            if operacoes:
                operacoes.pop()
        elif tecla == pygame.K_c:
            if self.modo_3d:
                self.operacoes_3d.clear()
            else:
                self.operacoes_2d.clear()

    def _ajustar_parametro_transformacao(self, direcao: int) -> None:
        indice = self.selecao_operacao
        parametros = self.parametros_3d if self.modo_3d else self.parametros_2d
        if not self.modo_3d and indice == 4:
            referencia_atual = round(parametros[indice][0])
            parametros[indice][0] = float(
                (referencia_atual + direcao) % len(REFERENCIAS_REFLEXAO_2D)
            )
            return
        if self.modo_3d and indice == 6:
            plano_atual = round(parametros[indice][0])
            parametros[indice][0] = float(
                (plano_atual + direcao) % len(PLANOS_REFLEXAO_3D)
            )
            return

        componente = 0
        valor = parametros[indice][componente]
        if (not self.modo_3d and indice == 2) or (self.modo_3d and indice == 1):
            parametros[indice][componente] = max(0.1, valor + 0.1 * direcao)
        elif not self.modo_3d and indice == 3:
            parametros[indice][componente] = valor + 0.05 * direcao
        elif self.modo_3d and indice == 5:
            parametros[indice][componente] = valor + 0.05 * direcao
        else:
            parametros[indice][componente] = valor + 5.0 * direcao

    def _parametros_selecionados(self) -> list[float]:
        parametros = self.parametros_3d if self.modo_3d else self.parametros_2d
        return parametros[self.selecao_operacao]

    def _valor_parametro_atual(self, componente: int) -> float:
        if self.item == 1:
            return self.parametros_item1[self.primitiva][componente]
        if self.item == 3:
            return self._parametros_selecionados()[componente]
        if self.item == 4:
            return self.parametros_imagem[self.operacao_imagem][componente]
        if self.item == 5:
            return self.controle_bezier[self.ponto_bezier_selecionado][componente]
        raise ValueError("Esta tela não possui campos numéricos")

    def _definir_parametro_atual(self, componente: int, valor: float) -> None:
        if self.item == 1:
            self.parametros_item1[self.primitiva][componente] = float(round(valor))
        elif self.item == 3:
            self._parametros_selecionados()[componente] = valor
        elif self.item == 4:
            self.parametros_imagem[self.operacao_imagem][componente] = valor
        elif self.item == 5:
            ponto = list(self.controle_bezier[self.ponto_bezier_selecionado])
            ponto[componente] = valor
            self.controle_bezier[self.ponto_bezier_selecionado] = (ponto[0], ponto[1])

    def _parametro_valido(self, componente: int, valor: float) -> bool:
        if not math.isfinite(valor):
            return False
        if self.item == 1:
            if not valor.is_integer() or abs(valor) > 1000:
                return False
            candidatos = self.parametros_item1[self.primitiva].copy()
            candidatos[componente] = valor
            if self.primitiva in (2, 3, 4):
                return 0 < candidatos[2] <= 500
            if self.primitiva == 5:
                return 0 < candidatos[2] <= 500 and 0 < candidatos[3] <= 500
            if self.primitiva == 6:
                p = candidatos[2]
                alcance = candidatos[3]
                return (
                    0 < abs(p) <= 500
                    and 0 < alcance <= 500
                    and alcance * alcance / (4 * abs(p)) <= 1000
                )
            if self.primitiva == 7:
                valido = (
                    0 < candidatos[2] <= 500
                    and 0 < candidatos[3] <= 500
                    and candidatos[2] <= candidatos[4] <= 500
                )
                if not valido:
                    return False
                a, b, alcance = candidatos[2], candidatos[3], candidatos[4]
                y_maximo = b * math.sqrt((alcance * alcance) / (a * a) - 1)
                return y_maximo <= 1000
            return True
        if self.item == 3:
            escala = (
                (not self.modo_3d and self.selecao_operacao == 2)
                or (self.modo_3d and self.selecao_operacao == 1)
            )
            if escala:
                return 0 < valor <= 10
            if self.modo_3d and self.selecao_operacao == 5:
                return abs(valor) <= 5
            if not self.modo_3d and self.selecao_operacao == 3:
                return abs(valor) <= 5
            return True
        if self.item == 4:
            if self.operacao_imagem == 1:
                return 0.1 <= valor <= 5
            if self.operacao_imagem == 2:
                return abs(valor) <= 30
            if self.operacao_imagem == 4:
                return abs(valor) <= 3
            return True
        if self.item == 5:
            limites = ((40, LARGURA - 40), (170, 690))
            minimo, maximo = limites[componente]
            return minimo <= valor <= maximo
        return False

    def _iniciar_edicao_parametro(self, componente: int) -> None:
        valor = self._valor_parametro_atual(componente)
        self.campo_parametro_ativo = componente
        self.texto_parametro = f"{valor:g}"
        self.substituir_parametro = True
        self.erro_parametro = False

    def _cancelar_edicao_parametro(self) -> None:
        self.campo_parametro_ativo = None
        self.texto_parametro = ""
        self.substituir_parametro = False
        self.erro_parametro = False

    def _confirmar_edicao_parametro(self) -> bool:
        if self.campo_parametro_ativo is None:
            return True
        try:
            valor = float(self.texto_parametro)
        except ValueError:
            self.erro_parametro = True
            return False
        if not self._parametro_valido(self.campo_parametro_ativo, valor):
            self.erro_parametro = True
            return False

        self._definir_parametro_atual(self.campo_parametro_ativo, valor)
        self._cancelar_edicao_parametro()
        return True

    def _clicar_campo_parametro(self, posicao: tuple[int, int]) -> bool:
        for retangulo, componente in self.campos_parametros:
            if not retangulo.collidepoint(posicao):
                continue
            if self.campo_parametro_ativo is not None:
                if not self._confirmar_edicao_parametro():
                    return True
            self._iniciar_edicao_parametro(componente)
            return True
        return False

    def _processar_mouse_parametros(self, evento: pygame.event.Event) -> None:
        if evento.type != pygame.MOUSEBUTTONDOWN or evento.button != 1:
            return
        if self.item == 4:
            for retangulo, indice in self.botoes_imagens:
                if retangulo.collidepoint(evento.pos):
                    self._selecionar_imagem(indice)
                    return
        if self.item == 4 and self.operacao_imagem == 3:
            for retangulo, indice in self.botoes_reflexao_imagem:
                if retangulo.collidepoint(evento.pos):
                    self.parametros_imagem[3][0] = float(indice)
                    return
        if self._clicar_campo_parametro(evento.pos):
            return
        if self.campo_parametro_ativo is not None:
            self._confirmar_edicao_parametro()

    def _processar_mouse_transformacoes(self, evento: pygame.event.Event) -> None:
        if evento.type != pygame.MOUSEBUTTONDOWN or evento.button != 1:
            return
        if self.botao_adicionar and self.botao_adicionar.collidepoint(evento.pos):
            if self.campo_parametro_ativo is not None:
                if not self._confirmar_edicao_parametro():
                    return
            self._adicionar_transformacao()
            return
        for retangulo, indice in self.botoes_operacoes:
            if retangulo.collidepoint(evento.pos):
                if self.campo_parametro_ativo is not None:
                    if not self._confirmar_edicao_parametro():
                        return
                self.selecao_operacao = indice
                return
        if self._clicar_campo_parametro(evento.pos):
            return
        if self.campo_parametro_ativo is not None:
            self._confirmar_edicao_parametro()

    def _centro_atual_2d(self) -> tuple[float, float]:
        composta = compor_2d(matriz for _, matriz in self.operacoes_2d)
        return aplicar_ponto_2d(composta, CENTRO_OBJETO_2D)

    def _centro_atual_3d(self) -> tuple[float, float, float]:
        composta = compor_3d(matriz for _, matriz in self.operacoes_3d)
        return aplicar_ponto_3d(composta, CENTRO_CUBO)

    def _adicionar_transformacao(self) -> None:
        i = self.selecao_operacao
        if not self.modo_3d:
            p = self.parametros_2d[i]
            if i == 0:
                nome, matriz = f"T({p[0]:g},{p[1]:g})", translacao_2d(p[0], p[1])
            elif i == 1:
                nome, matriz = f"R({p[0]:g}°)", rotacao_2d(p[0])
            elif i == 2:
                nome, matriz = f"S({p[0]:g},{p[1]:g})", escala_2d(p[0], p[1])
            elif i == 3:
                nome, matriz = f"Sh({p[0]:g},{p[1]:g})", cisalhamento_2d(p[0], p[1])
            else:
                referencia = REFERENCIAS_REFLEXAO_2D[
                    round(p[0]) % len(REFERENCIAS_REFLEXAO_2D)
                ]
                nome = f"Reflexão {referencia.upper()}"
                matriz = reflexao_2d(referencia)
            if i != 0:
                # Leva o centro atual à origem, transforma e volta ao lugar.
                matriz = em_torno_de_2d(matriz, self._centro_atual_2d())
            self.operacoes_2d.append((nome, matriz))
        else:
            p = self.parametros_3d[i]
            if i == 0:
                nome, matriz = (
                    f"T3({p[0]:g},{p[1]:g},{p[2]:g})",
                    translacao_3d(p[0], p[1], p[2]),
                )
            elif i == 1:
                nome, matriz = (
                    f"S3({p[0]:g},{p[1]:g},{p[2]:g})",
                    escala_3d(p[0], p[1], p[2]),
                )
            elif i == 2:
                nome, matriz = f"Rx({p[0]:g}°)", rotacao_x(p[0])
            elif i == 3:
                nome, matriz = f"Ry({p[0]:g}°)", rotacao_y(p[0])
            elif i == 4:
                nome, matriz = f"Rz({p[0]:g}°)", rotacao_z(p[0])
            elif i == 5:
                matriz = cisalhamento_3d(*p)
                rotulos = ("xy", "xz", "yx", "yz", "zx", "zy")
                ativos = [
                    f"{rotulo}={valor:g}"
                    for rotulo, valor in zip(rotulos, p)
                    if abs(valor) > 1e-12
                ]
                nome = "Sh3(" + ",".join(ativos or ["0"]) + ")"
            else:
                plano = PLANOS_REFLEXAO_3D[
                    round(p[0]) % len(PLANOS_REFLEXAO_3D)
                ]
                nome, matriz = f"Reflexão {plano.upper()}", reflexao_3d(plano)
            if i != 0:
                # A transformação local usa o centro atual como ponto fixo.
                matriz = em_torno_de_3d(matriz, self._centro_atual_3d())
            self.operacoes_3d.append((nome, matriz))

    def _tecla_imagem(self, tecla: int) -> None:
        if tecla == pygame.K_i:
            self._selecionar_imagem((self.indice_imagem + 1) % len(self.imagens))
        elif tecla == pygame.K_PAGEUP:
            self._selecionar_imagem((self.indice_imagem - 1) % len(self.imagens))
        elif tecla == pygame.K_PAGEDOWN:
            self._selecionar_imagem((self.indice_imagem + 1) % len(self.imagens))
        elif tecla == pygame.K_RIGHT:
            self._cancelar_edicao_parametro()
            self.operacao_imagem = (self.operacao_imagem + 1) % 6
        elif tecla == pygame.K_LEFT:
            self._cancelar_edicao_parametro()
            self.operacao_imagem = (self.operacao_imagem - 1) % 6
        elif tecla in (pygame.K_UP, pygame.K_DOWN):
            direcao = 1 if tecla == pygame.K_UP else -1
            i = self.operacao_imagem
            if i == 1:
                self.parametros_imagem[i][0] = max(
                    0.3, self.parametros_imagem[i][0] + 0.2 * direcao
                )
            elif i == 2:
                self.parametros_imagem[i][0] += direcao
            elif i == 3:
                self.parametros_imagem[i][0] = 1.0 - self.parametros_imagem[i][0]
            elif i == 4:
                self.parametros_imagem[i][0] += 0.1 * direcao
            elif i == 5:
                self.parametros_imagem[i][0] += 5 * direcao

    def _selecionar_imagem(self, indice: int) -> None:
        self._cancelar_edicao_parametro()
        self.indice_imagem = indice % len(self.imagens)
        self.imagem = self.imagens[self.indice_imagem][1]
        self._cache_imagem_chave = None
        self._cache_imagem_dados = None

    def _processar_mouse(self, evento: pygame.event.Event) -> None:
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            for retangulo, indice in self.botoes_bezier:
                if retangulo.collidepoint(evento.pos):
                    if self.campo_parametro_ativo is not None:
                        if not self._confirmar_edicao_parametro():
                            return
                    self.ponto_bezier_selecionado = indice
                    return
            if self._clicar_campo_parametro(evento.pos):
                return
            if self.campo_parametro_ativo is not None:
                if not self._confirmar_edicao_parametro():
                    return
            mouse = evento.pos
            distancias = [math.dist(mouse, ponto) for ponto in self.controle_bezier]
            menor = min(range(4), key=distancias.__getitem__)
            if distancias[menor] <= 22:
                self.ponto_bezier_selecionado = menor
                self.ponto_arrastado = menor
        elif evento.type == pygame.MOUSEBUTTONUP and evento.button == 1:
            self.ponto_arrastado = None
        elif evento.type == pygame.MOUSEMOTION and self.ponto_arrastado is not None:
            x = min(LARGURA - 40, max(40, evento.pos[0]))
            y = min(690, max(170, evento.pos[1]))
            self.controle_bezier[self.ponto_arrastado] = (float(x), float(y))

    def _desenhar(self) -> None:
        self.tela.fill(FUNDO)
        if self.item == 0:
            self._desenhar_menu()
        else:
            getattr(self, f"_desenhar_item_{self.item}")()

    def _cabecalho(self, titulo: str, subtitulo: str) -> None:
        self._texto(titulo, (36, 24), self.fonte_titulo, TEXTO)
        self._texto(subtitulo, (38, 65), self.fonte, TEXTO_FRACO)
        self._texto("ESC  menu principal", (1000, 32), self.fonte_pequena, TEXTO_FRACO)

    def _desenhar_menu(self) -> None:
        self._texto(
            "Projeto de Computação Gráfica",
            (48, 42),
            pygame.font.SysFont("Segoe UI", 38, bold=True),
            TEXTO,
        )
        self._texto(
            "Unidade I · algoritmos implementados pixel a pixel",
            (50, 92),
            self.fonte,
            TEXTO_FRACO,
        )
        itens = [
            ("1", "Rasterização e cônicas", "Retas, círculos, elipse, parábola e hipérbole"),
            ("2", "Recorte", "Cohen–Sutherland, Sutherland–Hodgman e Weiler–Atherton"),
            ("3", "Transformações 2D e 3D", "Composição, isométrica, Mundo → Viewport e clipping"),
            ("4", "Transformações de imagem", "Escala, translação, reflexão, cisalhamento e rotação"),
            ("5", "Bézier cúbica", "Quatro pontos de controle editáveis"),
        ]
        for indice, (tecla, titulo, descricao) in enumerate(itens):
            coluna = indice % 2
            linha = indice // 2
            x = 50 + coluna * 565
            y = 145 + linha * 170
            largura = 530 if indice < 4 else 1095
            pygame.draw.rect(self.tela, PAINEL, (x, y, largura, 135), border_radius=12)
            pygame.draw.rect(self.tela, AZUL, (x, y, largura, 135), 2, border_radius=12)
            pygame.draw.circle(self.tela, AZUL, (x + 48, y + 46), 25)
            numero = self.fonte_titulo.render(tecla, True, FUNDO)
            self.tela.blit(numero, numero.get_rect(center=(x + 48, y + 45)))
            self._texto(titulo, (x + 88, y + 25), self.fonte_titulo, TEXTO)
            self._texto(descricao, (x + 30, y + 88), self.fonte_pequena, TEXTO_FRACO)
        self._texto("Pressione 1–5 para abrir · Q ou ESC para sair", (50, 700), self.fonte, AMARELO)

    def _desenhar_item_1(self) -> None:
        nomes = [
            "Reta DDA",
            "Reta Ponto Médio — oito oitantes",
            "Círculo — equação explícita",
            "Círculo — trigonométrico",
            "Círculo — Ponto Médio",
            "Elipse — Ponto Médio",
            "Parábola x² = 4py",
            "Hipérbole x²/a² − y²/b² = 1",
        ]
        self._cabecalho("Item 1 · Rasterização", nomes[self.primitiva])
        self._desenhar_campos_item1()
        painel = pygame.Rect(40, 150, 1120, 540)
        pygame.draw.rect(self.tela, PAINEL, painel, border_radius=10)
        centro = (600, 420)
        pygame.draw.line(self.tela, CINZA, (painel.left + 20, centro[1]), (painel.right - 20, centro[1]))
        pygame.draw.line(self.tela, CINZA, (centro[0], painel.top + 20), (centro[0], painel.bottom - 20))
        p = [round(valor) for valor in self.parametros_item1[self.primitiva]]

        if self.primitiva == 0:
            pontos = retas.dda(*p)
            self._pixels_cartesianos(pontos, centro, CIANO, 2)
            parametros = f"P1=({p[0]},{p[1]}), P2=({p[2]},{p[3]}) · incremento fracionário"
        elif self.primitiva == 1:
            destinos = [(300, 110), (110, 250), (-110, 250), (-300, 110), (-300, -110), (-110, -250), (110, -250), (300, -110)]
            for destino in destinos:
                self._pixels_cartesianos(retas.ponto_medio(0, 0, *destino), centro, CINZA, 1)
            self._pixels_cartesianos(retas.ponto_medio(*p), centro, VERDE, 3)
            parametros = f"P1=({p[0]},{p[1]}), P2=({p[2]},{p[3]}) · fundo: oito oitantes"
        elif self.primitiva in (2, 3, 4):
            algoritmos = [
                circunferencias.equacao_explicita,
                circunferencias.trigonometrica,
                circunferencias.ponto_medio,
            ]
            pontos = algoritmos[self.primitiva - 2](*p)
            self._pixels_cartesianos(pontos, centro, CIANO, 2)
            parametros = f"Centro=({p[0]},{p[1]}), R={p[2]} · 45° + simetria de ordem 8"
        elif self.primitiva == 5:
            pontos = elipse.ponto_medio(*p)
            self._pixels_cartesianos(pontos, centro, VERDE, 2)
            parametros = f"Centro=({p[0]},{p[1]}), rx={p[2]}, ry={p[3]} · regiões 1 e 2"
        elif self.primitiva == 6:
            pontos = conicas.parabola(*p)
            self._pixels_cartesianos(pontos, centro, AMARELO, 2)
            parametros = f"Vértice=({p[0]},{p[1]}), p={p[2]}, alcance={p[3]}"
        else:
            pontos = conicas.hiperbole(*p)
            self._pixels_cartesianos(pontos, centro, VERMELHO, 2)
            parametros = f"Centro=({p[0]},{p[1]}), a={p[2]}, b={p[3]}, alcance={p[4]}"

        self._texto(parametros, (60, 710), self.fonte_pequena, TEXTO_FRACO)
        self._texto("←/→ algoritmo · clique e digite · ENTER confirmar", (740, 710), self.fonte_pequena, AMARELO)

    def _desenhar_campos_item1(self) -> None:
        rotulos = [
            ["x1", "y1", "x2", "y2"],
            ["x1", "y1", "x2", "y2"],
            ["xc", "yc", "raio"],
            ["xc", "yc", "raio"],
            ["xc", "yc", "raio"],
            ["xc", "yc", "rx", "ry"],
            ["xv", "yv", "p", "alcance"],
            ["xc", "yc", "a", "b", "alcance"],
        ][self.primitiva]
        valores = self.parametros_item1[self.primitiva]
        self.campos_parametros = []
        x = 45
        for componente, (rotulo, valor) in enumerate(zip(rotulos, valores)):
            self._texto(rotulo, (x, 88), self.fonte_pequena, TEXTO_FRACO)
            retangulo = pygame.Rect(x, 106, 92, 34)
            pygame.draw.rect(self.tela, PAINEL, retangulo, border_radius=5)
            ativo = componente == self.campo_parametro_ativo
            cor_borda = VERMELHO if ativo and self.erro_parametro else AZUL if ativo else CINZA
            pygame.draw.rect(self.tela, cor_borda, retangulo, 2, border_radius=5)
            conteudo = self.texto_parametro if ativo else f"{valor:g}"
            superficie = self.fonte_pequena.render(conteudo or " ", True, TEXTO)
            self.tela.blit(superficie, superficie.get_rect(center=retangulo.center))
            self.campos_parametros.append((retangulo, componente))
            x += 135
        if self.erro_parametro:
            self._texto("use inteiros; medidas > 0 e p ≠ 0", (x + 5, 116), self.fonte_pequena, VERMELHO)

    def _desenhar_item_2(self) -> None:
        titulos = [
            "Cohen–Sutherland · linha animada",
            "Sutherland–Hodgman · recortador convexo",
            "Weiler–Atherton · múltiplas saídas",
        ]
        self._cabecalho("Item 2 · Recorte", titulos[self.modo_recorte])
        self._texto(
            "cinza: entrada · ciano: janela · verde: resultado",
            (50, 112),
            self.fonte_pequena,
            TEXTO_FRACO,
        )
        if self.modo_recorte == 0:
            janela = JANELA_COHEN
            janela_tela = Retangulo(380, 170, 820, 610)
            pygame.draw.rect(
                self.tela,
                CIANO,
                pygame.Rect(
                    janela_tela.xmin,
                    janela_tela.ymin,
                    janela_tela.largura,
                    janela_tela.altura,
                ),
                2,
            )
            centro = (100.0, 100.0)
            centro_tela = mundo_para_viewport(
                centro, janela, janela_tela, inverter_y=True
            )
            comprimento = COMPRIMENTO_LINHA_COHEN
            diagonal = math.hypot(janela.largura, janela.altura)
            # O sinal negativo e a inversão de Y produzem rotação horária na tela.
            angulo = -math.radians(self.angulo_linha)
            deslocamento = (
                math.cos(angulo) * comprimento / 2,
                math.sin(angulo) * comprimento / 2,
            )
            p1 = (centro[0] - deslocamento[0], centro[1] - deslocamento[1])
            p2 = (centro[0] + deslocamento[0], centro[1] + deslocamento[1])
            p1_tela = mundo_para_viewport(p1, janela, janela_tela, inverter_y=True)
            p2_tela = mundo_para_viewport(p2, janela, janela_tela, inverter_y=True)
            self._segmento_custom(p1_tela, p2_tela, CINZA)
            recortado = cohen_sutherland(p1, p2, janela)
            if recortado:
                intersecoes_tela = [
                    mundo_para_viewport(
                        ponto, janela, janela_tela, inverter_y=True
                    )
                    for ponto in recortado
                ]
                self._segmento_custom(
                    intersecoes_tela[0], intersecoes_tela[1], VERDE, espessura=3
                )
                for indice, (ponto, ponto_tela) in enumerate(
                    zip(recortado, intersecoes_tela), start=1
                ):
                    pygame.draw.circle(
                        self.tela,
                        AMARELO,
                        (round(ponto_tela[0]), round(ponto_tela[1])),
                        6,
                    )
                    x_rotulo = min(1010, max(50, ponto_tela[0] + 10))
                    y_rotulo = min(610, max(145, ponto_tela[1] - 25))
                    self._texto(
                        f"I{indice}=({ponto[0]:.1f}, {ponto[1]:.1f})",
                        (x_rotulo, y_rotulo),
                        self.fonte_pequena,
                        AMARELO,
                    )
                estado = "aceito após recorte"
            else:
                estado = "rejeitado"
            pygame.draw.circle(
                self.tela,
                VERMELHO,
                (round(centro_tela[0]), round(centro_tela[1])),
                5,
            )
            self._texto(
                "Janela lógica: x=[0,200], y=[0,200] · dimensão 200×200",
                (390, 142),
                self.fonte_pequena,
                CIANO,
            )
            self._texto("(0,200)", (310, 164), self.fonte_pequena, TEXTO_FRACO)
            self._texto("(200,200)", (825, 164), self.fonte_pequena, TEXTO_FRACO)
            self._texto("(0,0)", (330, 594), self.fonte_pequena, TEXTO_FRACO)
            self._texto("(200,0)", (825, 594), self.fonte_pequena, TEXTO_FRACO)
            if recortado:
                self._texto(
                    "Pontos calculados pelo Cohen–Sutherland: "
                    f"I1=({recortado[0][0]:.1f},{recortado[0][1]:.1f}) · "
                    f"I2=({recortado[1][0]:.1f},{recortado[1][1]:.1f})",
                    (50, 642),
                    self.fonte_pequena,
                    AMARELO,
                )
            self._texto(
                f"θ={self.angulo_linha:5.1f}° horário · L={comprimento:.0f} > diagonal={diagonal:.1f} · ponto médio=(100,100) · {estado}",
                (50, 670),
                self.fonte_pequena,
                TEXTO_FRACO,
            )
            self._texto(
                f"Outcodes: P1={codigo_regiao(p1, janela):04b} · P2={codigo_regiao(p2, janela):04b}",
                (50, 698),
                self.fonte_pequena,
                TEXTO_FRACO,
            )
        elif self.modo_recorte == 1:
            clip = [(350, 220), (900, 220), (980, 480), (760, 650), (330, 580)]
            sujeito = [(180, 330), (500, 130), (1040, 300), (870, 690), (500, 590), (210, 650)]
            resultado = sutherland_hodgman(sujeito, clip)
            self._poligono_custom(sujeito, CINZA)
            self._poligono_custom(clip, CIANO, espessura=2)
            self._poligono_custom(resultado, VERDE, espessura=3)
            self._texto(
                f"entrada={len(sujeito)} vértices · saída={len(resultado)} vértices",
                (50, 700),
                self.fonte_pequena,
                TEXTO_FRACO,
            )
        else:
            sujeito = [(150, 180), (700, 180), (700, 260), (300, 260), (300, 520), (700, 520), (700, 600), (150, 600)]
            clip = poligono_retangulo(Retangulo(450, 140, 850, 650))
            resultados = weiler_atherton(sujeito, clip)
            self._poligono_custom(sujeito, CINZA)
            self._poligono_custom(clip, CIANO, espessura=2)
            for poligono in resultados:
                self._poligono_custom(poligono, VERDE, espessura=3)
            self._texto(
                f"Lista de interseções ligada · {len(resultados)} polígonos independentes na saída",
                (50, 700),
                self.fonte_pequena,
                TEXTO_FRACO,
            )
        controles = "TAB  trocar rotina"
        if self.modo_recorte == 0:
            controles += " · ESPAÇO  pausar animação · R  reiniciar"
        self._texto(controles, (710, 88), self.fonte_pequena, AMARELO)

    def _desenhar_item_3(self) -> None:
        dimensao = (
            "3D · projeção paralela isométrica · eixos X/Y/Z"
            if self.modo_3d
            else "2D homogêneo"
        )
        self._cabecalho("Item 3 · Transformações compostas", dimensao)
        topo_viewport = 270 if self.modo_3d and self.selecao_operacao == 5 else 230
        viewport_original = Retangulo(45, topo_viewport, 545, 640)
        viewport_processada = Retangulo(655, topo_viewport, 1155, 640)
        mundo = Retangulo(-100, -85, 100, 85)
        titulo_original = (
            "Original · modelo 3D fora da origem"
            if self.modo_3d
            else "Original · janela do mundo x[-100,100], y[-85,85]"
        )
        self._painel_viewport(viewport_original, titulo_original)
        self._painel_viewport(
            viewport_processada,
            f"Processado · viewport (655,{topo_viewport})–(1155,640)",
        )
        if self.modo_3d:
            self._desenhar_eixos_3d(mundo, viewport_original)
            self._desenhar_eixos_3d(mundo, viewport_processada)
        else:
            self._eixos_viewport(mundo, viewport_original)
            self._eixos_viewport(mundo, viewport_processada)

        if self.modo_3d:
            vertices, arestas = cubo(ORIGEM_CUBO, TAMANHO_CUBO)
            original_2d = projetar_pontos(vertices)
            composta = compor_3d(matriz for _, matriz in self.operacoes_3d)
            transformados = aplicar_pontos_3d(composta, vertices)
            processado_2d = projetar_pontos(transformados)
            self._arestas_mapeadas(original_2d, arestas, mundo, viewport_original, AZUL)
            self._arestas_mapeadas(processado_2d, arestas, mundo, viewport_processada, VERDE)
            operacoes = self.operacoes_3d
            opcoes = self._opcoes_3d()
        else:
            composta = compor_2d(matriz for _, matriz in self.operacoes_2d)
            transformado = aplicar_pontos_2d(composta, OBJETO_2D)
            original_mapeado = [mundo_para_viewport(p, mundo, viewport_original, inverter_y=True) for p in OBJETO_2D]
            processado_mapeado = [mundo_para_viewport(p, mundo, viewport_processada, inverter_y=True) for p in transformado]
            self._poligono_custom(original_mapeado, AZUL, espessura=2)
            # Primeiro mapeia para a viewport, depois faz o recorte.
            recortado = sutherland_hodgman(processado_mapeado, poligono_retangulo(viewport_processada))
            self._poligono_custom(recortado, VERDE, espessura=3)
            operacoes = self.operacoes_2d
            opcoes = self._opcoes_2d()

        nomes_ordem = [nome for nome, _ in operacoes]
        ordem = " → ".join(nomes_ordem[-4:]) or "identidade"
        if len(nomes_ordem) > 4:
            ordem = "… → " + ordem
        self._texto("Ordem: " + ordem, (55, 665), self.fonte_pequena, TEXTO_FRACO)
        self._texto("Recorte aplicado após Mundo → NDC → Viewport", (750, 665), self.fonte_pequena, CIANO)
        self._texto(
            "Operações locais: T(-C) → transformação → T(C), sem exibir as etapas auxiliares",
            (55, 687),
            self.fonte_pequena,
            TEXTO_FRACO,
        )
        if self.modo_3d:
            self._texto(
                "Projeção paralela isométrica · visão (1,1,1) → origem · sem perspectiva ou ponto de fuga",
                (55, 710),
                self.fonte_pequena,
                CIANO,
            )
        self._menu_operacoes(opcoes)
        self._desenhar_campos_parametros()
        self._desenhar_botao_adicionar()
        self._texto("TAB  2D/3D · ←/→ operação · digite e ENTER confirma · Adicionar (ou ENTER novamente) inclui · BACKSPACE desfaz · C limpa", (45, 735), self.fonte_pequena, AMARELO)

    def _opcoes_2d(self) -> list[str]:
        p = self.parametros_2d
        referencia = REFERENCIAS_REFLEXAO_2D[
            round(p[4][0]) % len(REFERENCIAS_REFLEXAO_2D)
        ]
        rotulo = referencia.upper() if referencia in ("x", "y") else referencia
        return ["Translação", "Rotação", "Escala", "Cisalhamento", f"Reflexão {rotulo}"]

    def _opcoes_3d(self) -> list[str]:
        p = self.parametros_3d
        plano = PLANOS_REFLEXAO_3D[
            round(p[6][0]) % len(PLANOS_REFLEXAO_3D)
        ].upper()
        return [
            "Translação",
            "Escala",
            "Rotação X",
            "Rotação Y",
            "Rotação Z",
            "Cisalhamento",
            f"Reflexão {plano}",
        ]

    def _menu_operacoes(self, opcoes: list[str]) -> None:
        self.botoes_operacoes = []
        x = 50
        for indice, opcao in enumerate(opcoes):
            largura = 120 if len(opcoes) >= 6 else 140
            retangulo = pygame.Rect(x, 112, largura, 48)
            cor = AZUL if indice == self.selecao_operacao else PAINEL_CLARO
            pygame.draw.rect(self.tela, cor, retangulo, border_radius=7)
            texto_cor = FUNDO if indice == self.selecao_operacao else TEXTO
            superficie = self.fonte_pequena.render(opcao, True, texto_cor)
            self.tela.blit(superficie, superficie.get_rect(center=retangulo.center))
            self.botoes_operacoes.append((retangulo, indice))
            x += largura + 10

    def _desenhar_campos_parametros(self) -> None:
        self.campos_parametros = []
        reflexao = (
            (not self.modo_3d and self.selecao_operacao == 4)
            or (self.modo_3d and self.selecao_operacao == 6)
        )
        if reflexao:
            tipo = "plano" if self.modo_3d else "referência"
            valor = self._opcoes_3d()[-1] if self.modo_3d else self._opcoes_2d()[-1]
            self._texto(
                f"Parâmetro: {tipo} = {valor.split()[-1]} · ↑/↓ alterna",
                (50, 178),
                self.fonte_pequena,
                TEXTO_FRACO,
            )
            return

        rotacao = self.selecao_operacao in ((2, 3, 4) if self.modo_3d else (1,))
        if rotacao:
            rotulos = ["graus"]
        elif self.modo_3d and self.selecao_operacao in (0, 1):
            prefixo = "t" if self.selecao_operacao == 0 else "s"
            rotulos = [f"{prefixo}x", f"{prefixo}y", f"{prefixo}z"]
        elif self.modo_3d and self.selecao_operacao == 5:
            rotulos = ["xy", "xz", "yx", "yz", "zx", "zy"]
        elif not self.modo_3d and self.selecao_operacao in (0, 2, 3):
            prefixos = {0: "t", 2: "s", 3: "sh"}
            prefixo = prefixos[self.selecao_operacao]
            rotulos = [f"{prefixo}x", f"{prefixo}y"]
        else:
            rotulos = ["valor"]

        self._texto("Parâmetros:", (50, 178), self.fonte_pequena, TEXTO_FRACO)
        valores = self._parametros_selecionados()
        x = 155
        linha_dupla = self.modo_3d and self.selecao_operacao == 5
        for componente, (rotulo, valor) in enumerate(zip(rotulos, valores)):
            if linha_dupla:
                x = 155 + (componente % 3) * 160
                y = 178 + (componente // 3) * 39
            else:
                y = 178
            self._texto(rotulo, (x, y), self.fonte_pequena, TEXTO_FRACO)
            retangulo = pygame.Rect(x + 42, y - 12, 92, 34)
            pygame.draw.rect(self.tela, PAINEL, retangulo, border_radius=5)
            ativo = componente == self.campo_parametro_ativo
            cor_borda = VERMELHO if ativo and self.erro_parametro else AZUL if ativo else CINZA
            pygame.draw.rect(self.tela, cor_borda, retangulo, 2, border_radius=5)
            conteudo = self.texto_parametro if ativo else f"{valor:g}"
            superficie = self.fonte_pequena.render(conteudo or " ", True, TEXTO)
            self.tela.blit(superficie, superficie.get_rect(center=retangulo.center))
            self.campos_parametros.append((retangulo, componente))
            if not linha_dupla:
                x += 160

        aviso = "valor inválido" if self.erro_parametro else "clique no campo para editar"
        cor = VERMELHO if self.erro_parametro else TEXTO_FRACO
        aviso_posicao = (650, 217) if linha_dupla else (x + 10, 178)
        self._texto(aviso, aviso_posicao, self.fonte_pequena, cor)

    def _desenhar_botao_adicionar(self) -> None:
        self.botao_adicionar = pygame.Rect(1000, 166, 140, 34)
        pygame.draw.rect(self.tela, VERDE, self.botao_adicionar, border_radius=5)
        superficie = self.fonte_pequena.render("Adicionar", True, PAINEL)
        self.tela.blit(
            superficie,
            superficie.get_rect(center=self.botao_adicionar.center),
        )

    def _painel_viewport(self, viewport: Retangulo, titulo: str) -> None:
        pygame.draw.rect(
            self.tela,
            PAINEL,
            pygame.Rect(viewport.xmin, viewport.ymin, viewport.largura, viewport.altura),
        )
        pygame.draw.rect(
            self.tela,
            CIANO,
            pygame.Rect(viewport.xmin, viewport.ymin, viewport.largura, viewport.altura),
            2,
        )
        self._texto(titulo, (viewport.xmin, viewport.ymin - 24), self.fonte_pequena, TEXTO_FRACO)

    def _eixos_viewport(self, mundo: Retangulo, viewport: Retangulo) -> None:
        origem = mundo_para_viewport((0, 0), mundo, viewport, inverter_y=True)
        pygame.draw.line(self.tela, CINZA, (viewport.xmin, origem[1]), (viewport.xmax, origem[1]))
        pygame.draw.line(self.tela, CINZA, (origem[0], viewport.ymin), (origem[0], viewport.ymax))

    def _desenhar_eixos_3d(
        self, mundo: Retangulo, viewport: Retangulo
    ) -> None:
        """Desenha o triedro do mundo depois da projeção isométrica."""
        origem_3d = (0.0, 0.0, 0.0)
        eixos = (
            ("X", (55.0, 0.0, 0.0), VERMELHO),
            ("Y", (0.0, 55.0, 0.0), VERDE),
            ("Z", (0.0, 0.0, 55.0), AZUL),
        )
        origem_projetada = projetar_pontos([origem_3d])[0]
        origem_tela = mundo_para_viewport(
            origem_projetada, mundo, viewport, inverter_y=True
        )
        pygame.draw.circle(
            self.tela,
            TEXTO,
            (round(origem_tela[0]), round(origem_tela[1])),
            4,
        )
        self._texto(
            "O",
            (origem_tela[0] + 6, origem_tela[1] + 4),
            self.fonte_pequena,
            TEXTO,
        )
        for rotulo, extremo_3d, cor in eixos:
            extremo_projetado = projetar_pontos([extremo_3d])[0]
            extremo_tela = mundo_para_viewport(
                extremo_projetado, mundo, viewport, inverter_y=True
            )
            self._segmento_custom(origem_tela, extremo_tela, cor, espessura=2)
            pygame.draw.circle(
                self.tela,
                cor,
                (round(extremo_tela[0]), round(extremo_tela[1])),
                5,
            )
            self._texto(
                rotulo,
                (extremo_tela[0] + 7, extremo_tela[1] - 8),
                self.fonte_pequena,
                cor,
            )

    def _arestas_mapeadas(
        self,
        pontos: Sequence[Ponto],
        arestas: Iterable[tuple[int, int]],
        mundo: Retangulo,
        viewport: Retangulo,
        cor: Cor,
    ) -> None:
        mapeados = [mundo_para_viewport(p, mundo, viewport, inverter_y=True) for p in pontos]
        for a, b in arestas:
            # O recorte é feito depois do mapeamento.
            segmento = cohen_sutherland(mapeados[a], mapeados[b], viewport)
            if segmento:
                self._segmento_custom(segmento[0], segmento[1], cor, espessura=2)

    def _desenhar_item_4(self) -> None:
        nomes = ["Original", "Escala", "Translação", "Reflexão", "Cisalhamento", "Rotação"]
        self._cabecalho("Item 4 · Transformações de imagem", nomes[self.operacao_imagem])
        self._desenhar_seletor_imagem()
        self._desenhar_campos_item4()
        pygame.draw.rect(self.tela, PAINEL, (50, 135, 1100, 525), border_radius=10)
        nome_imagem = self.imagens[self.indice_imagem][0]
        largura = len(self.imagem[0])
        altura = len(self.imagem)
        i = self.operacao_imagem
        p = self.parametros_imagem[i]
        if i == 0:
            matriz = identidade(3)
            detalhe = "matriz identidade"
        elif i == 1:
            matriz = matriz_escala(p[0], p[1])
            detalhe = f"sx={p[0]:g}, sy={p[1]:g}"
        elif i == 2:
            matriz = matriz_translacao(p[0], p[1])
            detalhe = f"tx={p[0]:g}, ty={p[1]:g} pixels"
        elif i == 3:
            horizontal = p[0] < 0.5
            if horizontal:
                matriz = matriz_reflexao_horizontal(largura)
                detalhe = "reflexão horizontal pelo centro"
            else:
                matriz = matriz_reflexao_vertical(altura)
                detalhe = "reflexão vertical pelo centro"
        elif i == 4:
            matriz = matriz_cisalhamento(p[0], p[1])
            detalhe = f"shx={p[0]:g}, shy={p[1]:g}"
        else:
            matriz = matriz_rotacao_centro(p[0], largura, altura)
            detalhe = f"θ={p[0]:g}° em torno do centro"

        chave = (
            self.indice_imagem,
            i,
            *(round(valor, 10) for valor in p),
        )
        if chave != self._cache_imagem_chave or self._cache_imagem_dados is None:
            resultado = transformar(self.imagem, matriz, 255)
            xmin = min(0, resultado.origem_x)
            ymin = min(0, resultado.origem_y)
            xmax = max(largura, resultado.origem_x + resultado.largura)
            ymax = max(altura, resultado.origem_y + resultado.altura)
            alcance_x = max(1, xmax - xmin)
            alcance_y = max(1, ymax - ymin)
            limite = 16.0 if max(largura, altura) <= 32 else 1.4
            escala_visual = max(
                0.05,
                min(limite, 410 / alcance_x, 330 / alcance_y),
            )
            superficie_original = self._superficie_tons_cinza(
                self.imagem, escala_visual
            )
            superficie_resultado = self._superficie_tons_cinza(
                resultado.pixels, escala_visual
            )
            self._cache_imagem_chave = chave
            self._cache_imagem_dados = (
                resultado,
                escala_visual,
                superficie_original,
                superficie_resultado,
                xmin,
                ymin,
                xmax,
                ymax,
            )
        (
            resultado,
            escala_visual,
            superficie_original,
            superficie_resultado,
            xmin,
            ymin,
            xmax,
            ymax,
        ) = self._cache_imagem_dados

        meio_x = (xmin + xmax) / 2
        meio_y = (ymin + ymax) / 2
        origem_esquerda = (
            300 - meio_x * escala_visual,
            390 - meio_y * escala_visual,
        )
        origem_direita = (
            850 - meio_x * escala_visual,
            390 - meio_y * escala_visual,
        )
        self._texto(f"Imagem fornecida · {nome_imagem}", (125, 158), self.fonte, AZUL)
        self._texto("Resultado sem corte", (725, 158), self.fonte, VERDE)
        posicao_original = (round(origem_esquerda[0]), round(origem_esquerda[1]))
        self.tela.blit(superficie_original, posicao_original)
        pygame.draw.rect(
            self.tela,
            AZUL,
            (*posicao_original, *superficie_original.get_size()),
            1,
        )
        posicao_resultado = (
            round(origem_direita[0] + resultado.origem_x * escala_visual),
            round(origem_direita[1] + resultado.origem_y * escala_visual),
        )
        self.tela.blit(superficie_resultado, posicao_resultado)
        pygame.draw.rect(
            self.tela,
            VERDE,
            (*posicao_resultado, *superficie_resultado.get_size()),
            1,
        )
        origem_esquerda_inteira = (round(origem_esquerda[0]), round(origem_esquerda[1]))
        origem_direita_inteira = (round(origem_direita[0]), round(origem_direita[1]))
        pygame.draw.circle(self.tela, AMARELO, origem_esquerda_inteira, 4)
        pygame.draw.circle(self.tela, AMARELO, origem_direita_inteira, 4)
        self._texto("origem", (origem_esquerda[0] - 25, origem_esquerda[1] - 28), self.fonte_pequena, AMARELO)
        self._texto("origem", (origem_direita[0] - 25, origem_direita[1] - 28), self.fonte_pequena, AMARELO)
        self._texto(
            f"{detalhe} · entrada={largura}×{altura} · saída={resultado.largura}×{resultado.altura}",
            (70, 610),
            self.fonte_pequena,
            TEXTO_FRACO,
        )
        self._texto(
            f"origem da saída=({resultado.origem_x},{resultado.origem_y}) · visualização={escala_visual:.2f}×",
            (70, 635),
            self.fonte_pequena,
            TEXTO_FRACO,
        )
        self._texto("Mapeamento inverso (vizinho mais próximo): nenhum pygame.transform", (650, 622), self.fonte_pequena, CIANO)
        controles = "I ou botões < >  trocar imagem · ←/→ operador"
        if i in (1, 2, 4, 5):
            controles += " · clique e digite · ENTER confirmar"
        elif i == 3:
            controles += " · clique ou ↑/↓ para alternar"
        self._texto(controles, (480, 690), self.fonte_pequena, AMARELO)

    def _desenhar_seletor_imagem(self) -> None:
        self.botoes_imagens = []
        self._texto("Imagem:", (45, 98), self.fonte_pequena, TEXTO_FRACO)
        anterior = pygame.Rect(110, 86, 34, 34)
        nome = pygame.Rect(150, 86, 190, 34)
        proxima = pygame.Rect(346, 86, 34, 34)
        for retangulo, texto_botao, indice in (
            (anterior, "<", self.indice_imagem - 1),
            (proxima, ">", self.indice_imagem + 1),
        ):
            pygame.draw.rect(self.tela, AZUL, retangulo, border_radius=5)
            superficie = self.fonte_pequena.render(texto_botao, True, PAINEL)
            self.tela.blit(superficie, superficie.get_rect(center=retangulo.center))
            self.botoes_imagens.append((retangulo, indice % len(self.imagens)))
        pygame.draw.rect(self.tela, PAINEL, nome, border_radius=5)
        pygame.draw.rect(self.tela, CINZA, nome, 1, border_radius=5)
        arquivo = self.imagens[self.indice_imagem][0]
        superficie = self.fonte_pequena.render(arquivo, True, TEXTO)
        self.tela.blit(superficie, superficie.get_rect(center=nome.center))

    def _desenhar_campos_item4(self) -> None:
        rotulos = {
            1: ["sx", "sy"],
            2: ["tx", "ty"],
            4: ["shx", "shy"],
            5: ["graus"],
        }.get(self.operacao_imagem, [])
        valores = self.parametros_imagem[self.operacao_imagem]
        self.campos_parametros = []
        self.botoes_reflexao_imagem = []
        if self.operacao_imagem == 3:
            self._texto("direção:", (420, 98), self.fonte_pequena, TEXTO_FRACO)
            atual = round(valores[0])
            for indice, nome in enumerate(("Horizontal", "Vertical")):
                retangulo = pygame.Rect(500 + indice * 130, 86, 120, 34)
                selecionado = indice == atual
                pygame.draw.rect(
                    self.tela,
                    AZUL if selecionado else PAINEL_CLARO,
                    retangulo,
                    border_radius=5,
                )
                cor_texto = PAINEL if selecionado else TEXTO
                superficie = self.fonte_pequena.render(nome, True, cor_texto)
                self.tela.blit(
                    superficie,
                    superficie.get_rect(center=retangulo.center),
                )
                self.botoes_reflexao_imagem.append((retangulo, indice))
            return
        x = 420
        for componente, (rotulo, valor) in enumerate(zip(rotulos, valores)):
            self._texto(rotulo, (x, 98), self.fonte_pequena, TEXTO_FRACO)
            retangulo = pygame.Rect(x + 45, 86, 86, 34)
            pygame.draw.rect(self.tela, PAINEL, retangulo, border_radius=5)
            ativo = componente == self.campo_parametro_ativo
            cor_borda = VERMELHO if ativo and self.erro_parametro else AZUL if ativo else CINZA
            pygame.draw.rect(self.tela, cor_borda, retangulo, 2, border_radius=5)
            conteudo = self.texto_parametro if ativo else f"{valor:g}"
            superficie = self.fonte_pequena.render(conteudo or " ", True, TEXTO)
            self.tela.blit(superficie, superficie.get_rect(center=retangulo.center))
            self.campos_parametros.append((retangulo, componente))
            x += 155
        if self.erro_parametro:
            self._texto("valor inválido", (x + 5, 98), self.fonte_pequena, VERMELHO)

    def _desenhar_item_5(self) -> None:
        self._cabecalho("Item 5 · Bézier cúbica", "B(t) com quatro pontos de controle, 0 ≤ t ≤ 1")
        self._desenhar_controles_bezier()
        pygame.draw.rect(self.tela, PAINEL, (35, 150, 1130, 555), border_radius=10)
        for a, b in zip(self.controle_bezier, self.controle_bezier[1:]):
            self._segmento_custom(a, b, CINZA)
        curva = bezier.curva_cubica(self.controle_bezier, self.segmentos_bezier)
        for a, b in zip(curva, curva[1:]):
            self._segmento_custom(a, b, VERDE, espessura=2)
        for indice, ponto in enumerate(self.controle_bezier):
            cor = AMARELO if indice in (0, 3) else AZUL
            raio = 11 if indice == self.ponto_bezier_selecionado else 9
            pygame.draw.circle(self.tela, cor, (round(ponto[0]), round(ponto[1])), raio)
            pygame.draw.circle(self.tela, FUNDO, (round(ponto[0]), round(ponto[1])), 9, 2)
            self._texto(f"P{indice}", (ponto[0] + 12, ponto[1] - 12), self.fonte_pequena, cor)
        self._texto(
            f"B(0)=P0 · B(1)=P3 · {self.segmentos_bezier} segmentos",
            (50, 720),
            self.fonte_pequena,
            TEXTO_FRACO,
        )
        self._texto("Arraste ou digite P0…P3 · +/- amostras · R restaurar", (700, 720), self.fonte_pequena, AMARELO)

    def _desenhar_controles_bezier(self) -> None:
        self.botoes_bezier = []
        x = 50
        for indice in range(4):
            retangulo = pygame.Rect(x, 105, 50, 32)
            selecionado = indice == self.ponto_bezier_selecionado
            pygame.draw.rect(
                self.tela,
                AZUL if selecionado else PAINEL_CLARO,
                retangulo,
                border_radius=5,
            )
            cor = PAINEL if selecionado else TEXTO
            superficie = self.fonte_pequena.render(f"P{indice}", True, cor)
            self.tela.blit(superficie, superficie.get_rect(center=retangulo.center))
            self.botoes_bezier.append((retangulo, indice))
            x += 60

        self._texto("coordenadas:", (320, 113), self.fonte_pequena, TEXTO_FRACO)
        valores = self.controle_bezier[self.ponto_bezier_selecionado]
        self.campos_parametros = []
        x = 430
        for componente, (rotulo, valor) in enumerate(zip(("x", "y"), valores)):
            self._texto(rotulo, (x, 113), self.fonte_pequena, TEXTO_FRACO)
            retangulo = pygame.Rect(x + 22, 104, 90, 34)
            pygame.draw.rect(self.tela, PAINEL, retangulo, border_radius=5)
            ativo = componente == self.campo_parametro_ativo
            cor_borda = VERMELHO if ativo and self.erro_parametro else AZUL if ativo else CINZA
            pygame.draw.rect(self.tela, cor_borda, retangulo, 2, border_radius=5)
            conteudo = self.texto_parametro if ativo else f"{valor:g}"
            superficie = self.fonte_pequena.render(conteudo or " ", True, TEXTO)
            self.tela.blit(superficie, superficie.get_rect(center=retangulo.center))
            self.campos_parametros.append((retangulo, componente))
            x += 135
        if self.erro_parametro:
            self._texto("coordenada fora da área", (715, 113), self.fonte_pequena, VERMELHO)

    def _texto(
        self,
        conteudo: str,
        posicao: tuple[float, float],
        fonte: pygame.font.Font,
        cor: Cor,
    ) -> None:
        self.tela.blit(fonte.render(conteudo, True, cor), (round(posicao[0]), round(posicao[1])))

    def _ativar_pixel(self, x: int, y: int, cor: Cor, espessura: int = 1) -> None:
        deslocamento = -(espessura // 2)
        for dy in range(espessura):
            for dx in range(espessura):
                px = x + deslocamento + dx
                py = y + deslocamento + dy
                if 0 <= px < LARGURA and 0 <= py < ALTURA:
                    self.tela.set_at((px, py), cor)

    def _segmento_custom(
        self, a: Ponto, b: Ponto, cor: Cor, espessura: int = 1
    ) -> None:
        for x, y in retas.ponto_medio(round(a[0]), round(a[1]), round(b[0]), round(b[1])):
            self._ativar_pixel(x, y, cor, espessura)

    def _poligono_custom(
        self, pontos: Sequence[Ponto], cor: Cor, espessura: int = 1
    ) -> None:
        if len(pontos) < 2:
            return
        for a, b in zip(pontos, pontos[1:] + pontos[:1]):
            self._segmento_custom(a, b, cor, espessura)

    def _pixels_cartesianos(
        self,
        pontos: Iterable[tuple[int, int]],
        centro: tuple[int, int],
        cor: Cor,
        espessura: int,
    ) -> None:
        for x, y in pontos:
            self._ativar_pixel(centro[0] + x, centro[1] - y, cor, espessura)

    @staticmethod
    def _superficie_tons_cinza(
        imagem: list[list[int]], escala: float
    ) -> pygame.Surface:
        """Converte a matriz PGM em superfície sem usar pygame.transform."""
        altura = len(imagem)
        largura = len(imagem[0])
        largura_tela = max(1, round(largura * escala))
        altura_tela = max(1, round(altura * escala))
        superficie = pygame.Surface((largura_tela, altura_tela))
        for y_tela in range(altura_tela):
            y = min(altura - 1, int(y_tela / escala))
            for x_tela in range(largura_tela):
                x = min(largura - 1, int(x_tela / escala))
                tom = max(0, min(255, round(imagem[y][x])))
                superficie.set_at((x_tela, y_tela), (tom, tom, tom))
        return superficie
