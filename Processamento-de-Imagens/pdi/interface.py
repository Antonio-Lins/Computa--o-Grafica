"""Interface Tkinter do laboratório de Processamento de Imagens."""

from __future__ import annotations

import math
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from .arquivos import bytes_pgm, carregar_imagem, salvar_pgm, salvar_png
from .filtros import FILTROS, aplicar_filtro
from .histograma import calcular_histograma, equalizar_histograma
from .intensidade import TRANSFORMACOES, aplicar_transformacao
from .modelo import ImagemCinza
from .morfismo import morfismo, pontos_padrao, reduzir_para_limite
from .morfologia import (
    ELEMENTOS,
    OPERACOES_BINARIAS,
    OPERACOES_CINZA,
    aplicar_morfologia,
    binarizar,
)
from .operacoes import OPERACOES, operar

PASTA_IMAGENS = Path(__file__).resolve().parent.parent / "imagens"


def escolher_imagem() -> str:
    return filedialog.askopenfilename(
        title="Abrir imagem PGM ou PBM",
        initialdir=PASTA_IMAGENS,
        filetypes=[("Imagens Netpbm", "*.pgm *.pbm"), ("Todos os arquivos", "*.*")],
    )


def carregar_com_dialogo() -> ImagemCinza | None:
    caminho = escolher_imagem()
    if not caminho:
        return None
    try:
        return carregar_imagem(caminho)
    except (OSError, ValueError) as erro:
        messagebox.showerror("Erro ao carregar", str(erro))
        return None


def carregar_do_projeto(nome: str) -> ImagemCinza | None:
    try:
        return carregar_imagem(PASTA_IMAGENS / nome)
    except (OSError, ValueError) as erro:
        messagebox.showerror("Imagem não encontrada", str(erro))
        return None


def salvar_resultado(imagem: ImagemCinza | None) -> None:
    if imagem is None:
        messagebox.showwarning("Aviso", "Ainda não existe um resultado para salvar.")
        return
    caminho = filedialog.asksaveasfilename(
        title="Salvar resultado",
        initialdir=PASTA_IMAGENS,
        defaultextension=".pgm",
        filetypes=[("PGM", "*.pgm"), ("PNG", "*.png")],
    )
    if not caminho:
        return
    try:
        if caminho.lower().endswith(".png"):
            salvar_png(imagem, caminho)
        else:
            salvar_pgm(imagem, caminho)
    except OSError as erro:
        messagebox.showerror("Erro ao salvar", str(erro))
        return
    messagebox.showinfo("Resultado salvo", caminho)


class Visor(ttk.Frame):
    def __init__(
        self,
        master: tk.Misc,
        titulo: str,
        largura: int = 320,
        altura: int = 320,
        ao_clicar=None,
    ) -> None:
        super().__init__(master)
        self.ao_clicar = ao_clicar
        self.rotulo_titulo = ttk.Label(
            self, text=titulo, font=("Segoe UI", 10, "bold")
        )
        self.rotulo_titulo.pack(anchor="w")
        self.canvas = tk.Canvas(
            self,
            width=largura,
            height=altura,
            bg="white",
            highlightthickness=1,
            highlightbackground="#888",
        )
        self.canvas.pack()
        self.info = ttk.Label(self, text="nenhuma imagem", foreground="#666")
        self.info.pack(anchor="w")
        self._foto = None
        self._imagem: ImagemCinza | None = None
        self._escala = 1.0
        self._origem = (0.0, 0.0)
        if ao_clicar is not None:
            self.canvas.bind("<Button-1>", self._tratar_clique)

    def _tratar_clique(self, evento: tk.Event) -> None:
        if self._imagem is None or self.ao_clicar is None:
            return
        x = (evento.x - self._origem[0]) / self._escala
        y = (evento.y - self._origem[1]) / self._escala
        if 0 <= x < self._imagem.largura and 0 <= y < self._imagem.altura:
            self.ao_clicar(x, y)

    def mostrar(self, imagem: ImagemCinza) -> None:
        self._imagem = imagem
        largura_canvas = int(self.canvas["width"])
        altura_canvas = int(self.canvas["height"])
        # O PGM é entregue ao Tk em memória, sem criar um arquivo a cada quadro.
        foto = tk.PhotoImage(data=bytes_pgm(imagem), master=self.canvas)

        fator_reducao = max(
            1,
            math.ceil(imagem.largura / largura_canvas),
            math.ceil(imagem.altura / altura_canvas),
        )
        if fator_reducao > 1:
            foto = foto.subsample(fator_reducao, fator_reducao)
        elif imagem.largura * 2 <= largura_canvas and imagem.altura * 2 <= altura_canvas:
            fator_ampliacao = min(
                largura_canvas // imagem.largura,
                altura_canvas // imagem.altura,
            )
            if fator_ampliacao > 1:
                foto = foto.zoom(fator_ampliacao, fator_ampliacao)

        self._foto = foto
        self._escala = foto.width() / imagem.largura
        self._origem = (
            (largura_canvas - foto.width()) / 2,
            (altura_canvas - foto.height()) / 2,
        )
        self.canvas.delete("all")
        self.canvas.create_image(
            largura_canvas // 2,
            altura_canvas // 2,
            image=foto,
            anchor="center",
        )
        self.info.config(text=f"{imagem.largura} × {imagem.altura} pixels")

    def definir_titulo(self, titulo: str) -> None:
        self.rotulo_titulo.config(text=titulo)

    def marcar_pontos(
        self, pontos: list[tuple[float, float]], cor: str = "#d32f2f"
    ) -> None:
        if self._imagem is None:
            return
        for indice, (x, y) in enumerate(pontos):
            cx = self._origem[0] + x * self._escala
            cy = self._origem[1] + y * self._escala
            self.canvas.create_oval(
                cx - 5, cy - 5, cx + 5, cy + 5, fill=cor, outline="white"
            )
            self.canvas.create_text(
                cx + 10,
                cy - 10,
                text=f"P{indice + 1}",
                fill=cor,
                font=("Segoe UI", 9, "bold"),
            )


class AbaFiltros(ttk.Frame):
    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master, padding=10)
        self.original: ImagemCinza | None = None
        self.resultado: ImagemCinza | None = None
        self.chaves = list(FILTROS)

        barra = ttk.Frame(self)
        barra.pack(fill="x", pady=(0, 6))
        self.botao_indicada = ttk.Button(
            barra,
            text="Usar imagem indicada",
            command=self.carregar_indicada,
            style="Destaque.TButton",
        )
        self.botao_indicada.pack(side="left")
        self.botao_airplane = ttk.Button(
            barra,
            text="Usar Airplane.pgm",
            command=self.carregar_alternativa,
        )
        self.botao_airplane.pack(side="left", padx=(6, 0))
        ttk.Button(barra, text="Abrir outra", command=self.carregar).pack(
            side="left", padx=(6, 0)
        )
        ttk.Label(barra, text="Filtro:").pack(side="left", padx=(12, 3))
        self.combo = ttk.Combobox(
            barra,
            state="readonly",
            width=27,
            values=[FILTROS[chave].nome for chave in self.chaves],
        )
        self.combo.current(0)
        self.combo.pack(side="left")
        self.combo.bind("<<ComboboxSelected>>", self._atualizar_controles)

        ttk.Label(barra, text="Janela:").pack(side="left", padx=(12, 3))
        self.tamanho = ttk.Combobox(barra, state="readonly", width=4, values=(3, 5, 7))
        self.tamanho.current(0)
        self.tamanho.pack(side="left")
        self.rotulo_a = ttk.Label(barra, text="A (>1):")
        self.valor_a = tk.StringVar(value="1.5")
        self.entrada_a = ttk.Entry(barra, textvariable=self.valor_a, width=6)
        self.botao_aplicar = ttk.Button(
            barra, text="Aplicar", command=self.aplicar, style="Destaque.TButton"
        )
        self.botao_aplicar.pack(side="left", padx=10)
        ttk.Button(
            barra, text="Salvar", command=lambda: salvar_resultado(self.resultado)
        ).pack(side="left")

        self.sugestao = ttk.Label(self, foreground="#555")
        self.sugestao.pack(anchor="w", pady=(0, 6))
        painel = ttk.Frame(self)
        painel.pack(fill="both", expand=True)
        self.visor_original = Visor(painel, "Imagem original")
        self.visor_original.grid(row=0, column=0, padx=8)
        self.visor_resultado = Visor(painel, "Resultado")
        self.visor_resultado.grid(row=0, column=1, padx=8)
        self._atualizar_controles()

    def _atualizar_controles(self, _evento=None) -> None:
        info = FILTROS[self.chaves[self.combo.current()]]
        self.tamanho.configure(state="readonly" if info.usa_tamanho else "disabled")
        # Mostra o botão de Airplane só para filtros de realce (têm duas imagens sugeridas).
        tem_alternativa = " ou " in info.imagem_sugerida
        if tem_alternativa:
            self.botao_indicada.configure(text="Usar Lena.pgm")
            self.botao_airplane.pack(side="left", padx=(6, 0), after=self.botao_indicada)
        else:
            self.botao_indicada.configure(text="Usar imagem indicada")
            self.botao_airplane.pack_forget()
        self.rotulo_a.pack_forget()
        self.entrada_a.pack_forget()
        if info.usa_alto_reforco:
            self.rotulo_a.pack(
                side="left", padx=(8, 2), before=self.botao_aplicar
            )
            self.entrada_a.pack(side="left", before=self.botao_aplicar)

    def carregar_indicada(self) -> None:
        sugestao = FILTROS[self.chaves[self.combo.current()]].imagem_sugerida
        nome = sugestao.split(" ou ", 1)[0]
        imagem = carregar_do_projeto(nome)
        if imagem is not None:
            self.original = imagem
            self.visor_original.definir_titulo(f"Entrada · {nome}")
            self.visor_original.mostrar(imagem)

    def carregar_alternativa(self) -> None:
        imagem = carregar_do_projeto("Airplane.pgm")
        if imagem is not None:
            self.original = imagem
            self.visor_original.definir_titulo("Entrada · Airplane.pgm")
            self.visor_original.mostrar(imagem)

    def carregar(self) -> None:
        imagem = carregar_com_dialogo()
        if imagem is not None:
            self.original = imagem
            self.visor_original.mostrar(imagem)

    def aplicar(self) -> None:
        if self.original is None:
            messagebox.showwarning("Aviso", "Carregue uma imagem primeiro.")
            return
        try:
            chave = self.chaves[self.combo.current()]
            self.resultado = aplicar_filtro(
                self.original,
                chave,
                int(self.tamanho.get() or 3),
                float(self.valor_a.get()),
            )
        except (ValueError, tk.TclError) as erro:
            messagebox.showerror("Parâmetro inválido", str(erro))
            return
        self.visor_resultado.definir_titulo(FILTROS[chave].nome)
        self.visor_resultado.mostrar(self.resultado)


class AbaOperacoes(ttk.Frame):
    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master, padding=10)
        self.imagem_a: ImagemCinza | None = None
        self.imagem_b: ImagemCinza | None = None
        self.resultado: ImagemCinza | None = None
        self.chaves = list(OPERACOES)

        barra = ttk.Frame(self)
        barra.pack(fill="x", pady=(0, 6))
        ttk.Button(
            barra,
            text="Usar Lena + Airplane",
            command=self.carregar_fornecidas,
            style="Destaque.TButton",
        ).pack(side="left")
        ttk.Button(barra, text="Carregar A", command=self.carregar_a).pack(side="left")
        ttk.Button(barra, text="Carregar B", command=self.carregar_b).pack(side="left", padx=6)
        ttk.Label(barra, text="Operação:").pack(side="left", padx=(12, 3))
        self.combo = ttk.Combobox(
            barra, state="readonly", width=25, values=list(OPERACOES.values())
        )
        self.combo.current(0)
        self.combo.pack(side="left")
        ttk.Button(
            barra, text="Aplicar", command=self.aplicar, style="Destaque.TButton"
        ).pack(side="left", padx=10)
        ttk.Button(
            barra, text="Salvar", command=lambda: salvar_resultado(self.resultado)
        ).pack(side="left")
        ttk.Label(
            self,
            foreground="#555",
        ).pack(anchor="w", pady=(0, 6))

        painel = ttk.Frame(self)
        painel.pack(fill="both", expand=True)
        self.visor_a = Visor(painel, "Imagem A", 300, 300)
        self.visor_a.grid(row=0, column=0, padx=5)
        self.visor_b = Visor(painel, "Imagem B", 300, 300)
        self.visor_b.grid(row=0, column=1, padx=5)
        self.visor_resultado = Visor(painel, "Resultado", 300, 300)
        self.visor_resultado.grid(row=0, column=2, padx=5)

    def carregar_a(self) -> None:
        imagem = carregar_com_dialogo()
        if imagem is not None:
            self.imagem_a = imagem
            self.visor_a.mostrar(imagem)

    def carregar_fornecidas(self) -> None:
        imagem_a = carregar_do_projeto("lena.pgm")
        imagem_b = carregar_do_projeto("Airplane.pgm")
        if imagem_a is None or imagem_b is None:
            return
        self.imagem_a, self.imagem_b = imagem_a, imagem_b
        self.visor_a.definir_titulo("Imagem A · lena.pgm")
        self.visor_b.definir_titulo("Imagem B · Airplane.pgm")
        self.visor_a.mostrar(imagem_a)
        self.visor_b.mostrar(imagem_b)

    def carregar_b(self) -> None:
        imagem = carregar_com_dialogo()
        if imagem is not None:
            self.imagem_b = imagem
            self.visor_b.mostrar(imagem)

    def aplicar(self) -> None:
        if self.imagem_a is None or self.imagem_b is None:
            messagebox.showwarning("Aviso", "Carregue as imagens A e B.")
            return
        try:
            self.resultado = operar(
                self.imagem_a, self.imagem_b, self.chaves[self.combo.current()]
            )
        except ValueError as erro:
            messagebox.showerror("Não foi possível aplicar", str(erro))
            return
        self.visor_resultado.definir_titulo(
            OPERACOES[self.chaves[self.combo.current()]]
        )
        self.visor_resultado.mostrar(self.resultado)


class AbaIntensidade(ttk.Frame):
    PARAMETROS = {
        "negativo": (),
        "gamma": (("γ (0 a 1):", "0.5"),),
        "logaritmica": (("a:", "45"),),
        "sigmoide": (("centro w:", "127"), ("largura σ:", "25")),
        "faixa_dinamica": (("w_target:", "64"),),
        "linear": (("a:", "1.2"), ("b:", "0")),
    }

    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master, padding=10)
        self.original: ImagemCinza | None = None
        self.resultado: ImagemCinza | None = None
        self.chaves = list(TRANSFORMACOES)

        barra = ttk.Frame(self)
        barra.pack(fill="x", pady=(0, 6))
        ttk.Button(
            barra,
            text="Usar lena.pgm",
            command=self.carregar_lena,
            style="Destaque.TButton",
        ).pack(side="left")
        ttk.Button(barra, text="Abrir outra", command=self.carregar).pack(
            side="left", padx=(6, 0)
        )
        ttk.Label(barra, text="Transformação:").pack(side="left", padx=(12, 3))
        self.combo = ttk.Combobox(
            barra,
            state="readonly",
            width=35,
            values=list(TRANSFORMACOES.values()),
        )
        self.combo.current(0)
        self.combo.pack(side="left")
        self.combo.bind("<<ComboboxSelected>>", self._montar_parametros)
        ttk.Button(
            barra, text="Aplicar", command=self.aplicar, style="Destaque.TButton"
        ).pack(side="left", padx=10)
        ttk.Button(
            barra, text="Salvar", command=lambda: salvar_resultado(self.resultado)
        ).pack(side="left")

        self.area_parametros = ttk.Frame(self)
        self.area_parametros.pack(fill="x", pady=(2, 8))
        self.variaveis: list[tk.StringVar] = []
        painel = ttk.Frame(self)
        painel.pack(fill="both", expand=True)
        self.visor_original = Visor(painel, "Imagem original")
        self.visor_original.grid(row=0, column=0, padx=8)
        self.visor_resultado = Visor(painel, "Resultado")
        self.visor_resultado.grid(row=0, column=1, padx=8)
        self._montar_parametros()

    def _montar_parametros(self, _evento=None) -> None:
        for filho in self.area_parametros.winfo_children():
            filho.destroy()
        self.variaveis = []
        chave = self.chaves[self.combo.current()]
        for rotulo, padrao in self.PARAMETROS[chave]:
            ttk.Label(self.area_parametros, text=rotulo).pack(side="left", padx=(0, 3))
            variavel = tk.StringVar(value=padrao)
            ttk.Entry(self.area_parametros, textvariable=variavel, width=8).pack(
                side="left", padx=(0, 12)
            )
            self.variaveis.append(variavel)
        if chave == "gamma":
            ttk.Label(self.area_parametros).pack(side="left")

    def carregar(self) -> None:
        imagem = carregar_com_dialogo()
        if imagem is not None:
            self.original = imagem
            self.visor_original.definir_titulo("Entrada · arquivo selecionado")
            self.visor_original.mostrar(imagem)

    def carregar_lena(self) -> None:
        imagem = carregar_do_projeto("lena.pgm")
        if imagem is not None:
            self.original = imagem
            self.visor_original.definir_titulo("Entrada · lena.pgm")
            self.visor_original.mostrar(imagem)

    def aplicar(self) -> None:
        if self.original is None:
            messagebox.showwarning("Aviso", "Carregue uma imagem primeiro.")
            return
        try:
            valores = [float(variavel.get()) for variavel in self.variaveis]
            valores += [0.0, 0.0]
            self.resultado = aplicar_transformacao(
                self.original,
                self.chaves[self.combo.current()],
                valores[0],
                valores[1],
            )
        except ValueError as erro:
            messagebox.showerror("Parâmetro inválido", str(erro))
            return
        self.visor_resultado.definir_titulo(
            TRANSFORMACOES[self.chaves[self.combo.current()]]
        )
        self.visor_resultado.mostrar(self.resultado)


class AbaHistograma(ttk.Frame):
    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master, padding=10)
        self.original: ImagemCinza | None = None
        self.resultado: ImagemCinza | None = None

        barra = ttk.Frame(self)
        barra.pack(fill="x", pady=(0, 6))
        ttk.Button(
            barra,
            text="Usar lena.pgm",
            command=self.carregar_lena,
            style="Destaque.TButton",
        ).pack(side="left")
        ttk.Button(barra, text="Abrir outra", command=self.carregar).pack(
            side="left", padx=6
        )
        ttk.Button(
            barra, text="Equalizar", command=self.equalizar, style="Destaque.TButton"
        ).pack(side="left", padx=8)
        ttk.Button(
            barra, text="Salvar", command=lambda: salvar_resultado(self.resultado)
        ).pack(side="left")

        imagens = ttk.Frame(self)
        imagens.pack(fill="x")
        self.visor_original = Visor(imagens, "Imagem original", 280, 270)
        self.visor_original.grid(row=0, column=0, padx=8)
        self.visor_resultado = Visor(imagens, "Imagem equalizada", 280, 270)
        self.visor_resultado.grid(row=0, column=1, padx=8)

        histogramas = ttk.Frame(self)
        histogramas.pack(fill="x", pady=8)
        coluna_1 = ttk.Frame(histogramas)
        coluna_1.pack(side="left", padx=(0, 12))
        ttk.Label(coluna_1, text="Histograma original").pack(anchor="w")
        self.histograma_original = tk.Canvas(
            coluna_1, width=500, height=130, bg="white", highlightthickness=1
        )
        self.histograma_original.pack()
        coluna_2 = ttk.Frame(histogramas)
        coluna_2.pack(side="left")
        ttk.Label(coluna_2, text="Histograma equalizado").pack(anchor="w")
        self.histograma_resultado = tk.Canvas(
            coluna_2, width=500, height=130, bg="white", highlightthickness=1
        )
        self.histograma_resultado.pack()

    def carregar(self) -> None:
        imagem = carregar_com_dialogo()
        if imagem is not None:
            self.original = imagem
            self.resultado = None
            self.visor_original.mostrar(imagem)
            self._desenhar_histograma(
                self.histograma_original, calcular_histograma(imagem)
            )
            self.histograma_resultado.delete("all")

    def carregar_lena(self) -> None:
        imagem = carregar_do_projeto("lena.pgm")
        if imagem is None:
            return
        self.original = imagem
        self.resultado = None
        self.visor_original.mostrar(imagem)
        self._desenhar_histograma(
            self.histograma_original, calcular_histograma(imagem)
        )
        self.histograma_resultado.delete("all")

    def equalizar(self) -> None:
        if self.original is None:
            messagebox.showwarning("Aviso", "Carregue lena.pgm primeiro.")
            return
        self.resultado = equalizar_histograma(self.original)
        self.visor_resultado.mostrar(self.resultado)
        self._desenhar_histograma(
            self.histograma_resultado, calcular_histograma(self.resultado)
        )

    @staticmethod
    def _desenhar_histograma(canvas: tk.Canvas, histograma: list[int]) -> None:
        canvas.delete("all")
        largura, altura = int(canvas["width"]), int(canvas["height"])
        maior = max(max(histograma), 1)
        largura_barra = largura / 256
        for nivel, frequencia in enumerate(histograma):
            altura_barra = frequencia * (altura - 4) / maior
            canvas.create_rectangle(
                nivel * largura_barra,
                altura - altura_barra,
                (nivel + 1) * largura_barra,
                altura,
                fill="#1769aa",
                outline="",
            )


class AbaMorfologia(ttk.Frame):
    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master, padding=10)
        self.original: ImagemCinza | None = None
        self.resultado: ImagemCinza | None = None

        barra = ttk.Frame(self)
        barra.pack(fill="x", pady=(0, 6))
        ttk.Button(
            barra,
            text="Usar exemplo",
            command=self.carregar_exemplo,
            style="Destaque.TButton",
        ).pack(side="left")
        ttk.Button(barra, text="Abrir outra", command=self.carregar).pack(
            side="left", padx=(6, 0)
        )
        ttk.Label(barra, text="Tipo:").pack(side="left", padx=(12, 3))
        self.tipo = ttk.Combobox(
            barra, state="readonly", width=16, values=("Binária", "Nível de cinza")
        )
        self.tipo.current(0)
        self.tipo.pack(side="left")
        self.tipo.bind("<<ComboboxSelected>>", self._atualizar_tipo)
        self.rotulo_limiar = ttk.Label(barra, text="Limiar:")
        self.rotulo_limiar.pack(side="left", padx=(12, 3))
        self.limiar = tk.StringVar(value="128")
        self.entrada_limiar = ttk.Entry(barra, textvariable=self.limiar, width=6)
        self.entrada_limiar.pack(side="left")

        barra_2 = ttk.Frame(self)
        barra_2.pack(fill="x", pady=(0, 6))
        ttk.Label(barra_2, text="Elemento:").pack(side="left")
        self.chaves_elementos = list(ELEMENTOS)
        self.elemento = ttk.Combobox(
            barra_2, state="readonly", width=18, values=list(ELEMENTOS.values())
        )
        self.elemento.current(0)
        self.elemento.pack(side="left", padx=(3, 12))
        ttk.Label(barra_2, text="Operação:").pack(side="left")
        self.operacao = ttk.Combobox(barra_2, state="readonly", width=30)
        self.operacao.pack(side="left", padx=(3, 12))
        ttk.Button(
            barra_2, text="Aplicar", command=self.aplicar, style="Destaque.TButton"
        ).pack(side="left")
        ttk.Button(
            barra_2, text="Salvar", command=lambda: salvar_resultado(self.resultado)
        ).pack(side="left", padx=8)
        self.observacao = ttk.Label(self, foreground="#555")
        self.observacao.pack(anchor="w", pady=(0, 6))

        painel = ttk.Frame(self)
        painel.pack(fill="both", expand=True)
        self.visor_original = Visor(painel, "Imagem original")
        self.visor_original.grid(row=0, column=0, padx=8)
        self.visor_resultado = Visor(painel, "Resultado")
        self.visor_resultado.grid(row=0, column=1, padx=8)
        self._atualizar_tipo()

    def _atualizar_tipo(self, _evento=None) -> None:
        binaria = self.tipo.current() == 0
        operacoes = OPERACOES_BINARIAS if binaria else OPERACOES_CINZA
        self.chaves_operacoes = list(operacoes)
        self.operacao.configure(values=list(operacoes.values()))
        self.operacao.current(0)
        estado = "normal" if binaria else "disabled"
        self.entrada_limiar.configure(state=estado)
        self.visor_original.definir_titulo("Imagem carregada")
        if self.original is not None:
            self.visor_original.mostrar(self.original)

    def carregar_exemplo(self) -> None:
        nome = "Lenasalp.pgm" if self.tipo.current() == 0 else "lena.pgm"
        imagem = carregar_do_projeto(nome)
        if imagem is not None:
            self.original = imagem
            self.visor_original.definir_titulo(f"Imagem carregada · {nome}")
            self.visor_original.mostrar(imagem)

    def carregar(self) -> None:
        imagem = carregar_com_dialogo()
        if imagem is not None:
            self.original = imagem
            self.visor_original.definir_titulo("Imagem carregada")
            self.visor_original.mostrar(imagem)

    def aplicar(self) -> None:
        if self.original is None:
            messagebox.showwarning("Aviso", "Carregue uma imagem primeiro.")
            return
        try:
            tipo = "binaria" if self.tipo.current() == 0 else "cinza"
            self.resultado = aplicar_morfologia(
                self.original,
                tipo,
                self.chaves_elementos[self.elemento.current()],
                self.chaves_operacoes[self.operacao.current()],
                int(self.limiar.get()),
            )
        except ValueError as erro:
            messagebox.showerror("Parâmetro inválido", str(erro))
            return
        if tipo == "binaria":
            entrada = binarizar(self.original, int(self.limiar.get()))
            self.visor_original.definir_titulo("Entrada binária usada na operação")
            self.visor_original.mostrar(entrada)
        else:
            self.visor_original.definir_titulo("Entrada em nível de cinza")
        self.visor_resultado.definir_titulo(
            (
                OPERACOES_BINARIAS
                if tipo == "binaria"
                else OPERACOES_CINZA
            )[self.chaves_operacoes[self.operacao.current()]]
        )
        self.visor_resultado.mostrar(self.resultado)


class AbaMorfismo(ttk.Frame):
    LIMITE_PREVIA = 300

    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master, padding=10)
        self.imagem_a: ImagemCinza | None = None
        self.imagem_b: ImagemCinza | None = None
        self.pontos_a: list[tuple[float, float]] | None = None
        self.pontos_b: list[tuple[float, float]] | None = None
        self.pontos_iniciais_a: list[tuple[float, float]] | None = None
        self.pontos_iniciais_b: list[tuple[float, float]] | None = None
        self.proximo_a = 0
        self.proximo_b = 0
        self.resultado: ImagemCinza | None = None
        self._animacao = 0
        self.alinhar = tk.BooleanVar(value=False)

        barra = ttk.Frame(self)
        barra.pack(fill="x", pady=(0, 5))
        ttk.Button(
            barra,
            text="Usar as duas fotos do projeto",
            command=self.carregar_fotos_projeto,
            style="Destaque.TButton",
        ).pack(side="left")
        ttk.Button(barra, text="Abrir foto de criança", command=self.carregar_a).pack(
            side="left", padx=(6, 0)
        )
        ttk.Button(barra, text="Abrir foto atual", command=self.carregar_b).pack(
            side="left", padx=6
        )
        ttk.Checkbutton(
            barra,
            text="Mostrar/ajustar pontos",
            variable=self.alinhar,
            command=self._alternar_alinhamento,
        ).pack(side="left", padx=(12, 0))

        barra_alinhamento = ttk.Frame(self)
        barra_alinhamento.pack(fill="x", pady=(0, 5))
        self.botao_restaurar = ttk.Button(
            barra_alinhamento,
            text="Restaurar pontos",
            command=self.restaurar_pontos,
            state="disabled",
        )
        self.botao_restaurar.pack(side="left")
        self.indicacao = ttk.Label(barra_alinhamento, foreground="#555")
        self.indicacao.pack(side="left", padx=8)

        barra_2 = ttk.Frame(self)
        barra_2.pack(fill="x", pady=(0, 6))
        ttk.Label(barra_2, text="Tempo t:").pack(side="left")
        self.tempo = tk.DoubleVar(value=0.5)
        self.escala_tempo = ttk.Scale(
            barra_2,
            from_=0,
            to=1,
            variable=self.tempo,
            orient="horizontal",
            length=250,
            command=self._mostrar_tempo,
        )
        self.escala_tempo.pack(side="left", padx=6)
        self.rotulo_tempo = ttk.Label(barra_2, text="0.50", width=5)
        self.rotulo_tempo.pack(side="left")
        ttk.Button(
            barra_2,
            text="Gerar quadro",
            command=self.aplicar,
            style="Destaque.TButton",
        ).pack(side="left", padx=8)
        ttk.Button(
            barra_2, text="Animar 0 → 1", command=self.animar
        ).pack(side="left")
        ttk.Button(barra_2, text="Parar", command=self.parar).pack(
            side="left", padx=(6, 0)
        )
        ttk.Button(
            barra_2, text="Salvar", command=lambda: salvar_resultado(self.resultado)
        ).pack(side="left", padx=8)

        # self.explicacao = ttk.Label(
        #     self,
        #     text=(
        #         "O enunciado exige a transição temporal entre a foto de criança e a atual. "
        #         "Os pontos não são exigidos e ficam ocultos; se ativados, P1/P2 alinham os olhos e P3 a boca."
        #     ),
        #     foreground="#555",
        #     wraplength=1080,
        # )
        # self.explicacao.pack(anchor="w", pady=(0, 6))
        painel = ttk.Frame(self)
        painel.pack(fill="both", expand=True)
        self.visor_a = Visor(painel, "Criança (A) · t=0", 300, 310, self._clicar_a)
        self.visor_a.grid(row=0, column=0, padx=5)
        self.visor_b = Visor(painel, "Atual (B) · t=1", 300, 310, self._clicar_b)
        self.visor_b.grid(row=0, column=1, padx=5)
        self.visor_resultado = Visor(painel, "Resultado · t=0.50", 300, 310)
        self.visor_resultado.grid(row=0, column=2, padx=5)
        # self._atualizar_indicacao()

    def _mostrar_tempo(self, valor: str) -> None:
        self.rotulo_tempo.config(text=f"{float(valor):.2f}")

    # def _atualizar_indicacao(self) -> None:
    #     if self.alinhar.get():
    #         texto = (
    #             f"Clique posições equivalentes · próximos: "
    #             f"A=P{self.proximo_a + 1}, B=P{self.proximo_b + 1}"
    #         )
    #     else:
    #         texto = "Alinhamento manual desativado — nenhum ponto interfere no resultado."
    #     self.indicacao.config(text=texto)

    def _preparar(self, imagem: ImagemCinza) -> ImagemCinza:
        return reduzir_para_limite(imagem, self.LIMITE_PREVIA)

    def _definir_a(self, imagem: ImagemCinza) -> None:
        self.imagem_a = self._preparar(imagem)
        self.pontos_a = pontos_padrao(self.imagem_a.largura, self.imagem_a.altura)
        self.pontos_iniciais_a = list(self.pontos_a)
        self.proximo_a = 0
        self._redesenhar_fotos()

    def _definir_b(self, imagem: ImagemCinza) -> None:
        self.imagem_b = self._preparar(imagem)
        self.pontos_b = pontos_padrao(self.imagem_b.largura, self.imagem_b.altura)
        self.pontos_iniciais_b = list(self.pontos_b)
        self.proximo_b = 0
        self._redesenhar_fotos()

    def carregar_fotos_projeto(self) -> None:
        crianca = carregar_do_projeto("retrato_crianca.pgm")
        adulto = carregar_do_projeto("retrato_adulto.pgm")
        if crianca is None or adulto is None:
            return
        self._definir_a(crianca)
        self._definir_b(adulto)
        # Correspondências aproximadas nas duas fotos fornecidas: olhos e boca.
        self.pontos_a = [
            (self.imagem_a.largura * 0.285, self.imagem_a.altura * 0.430),
            (self.imagem_a.largura * 0.535, self.imagem_a.altura * 0.420),
            (self.imagem_a.largura * 0.413, self.imagem_a.altura * 0.588),
        ]
        self.pontos_b = [
            (self.imagem_b.largura * 0.427, self.imagem_b.altura * 0.348),
            (self.imagem_b.largura * 0.632, self.imagem_b.altura * 0.348),
            (self.imagem_b.largura * 0.528, self.imagem_b.altura * 0.474),
        ]
        self.pontos_iniciais_a = list(self.pontos_a)
        self.pontos_iniciais_b = list(self.pontos_b)
        self.tempo.set(0.5)
        self.rotulo_tempo.config(text="0.50")
        self._atualizar_indicacao()

    def carregar_a(self) -> None:
        imagem = carregar_com_dialogo()
        if imagem is not None:
            self._definir_a(imagem)

    def carregar_b(self) -> None:
        imagem = carregar_com_dialogo()
        if imagem is not None:
            self._definir_b(imagem)

    def _alternar_alinhamento(self) -> None:
        estado = "normal" if self.alinhar.get() else "disabled"
        self.botao_restaurar.configure(state=estado)
        self._animacao += 1
        self._redesenhar_fotos()
        self._atualizar_indicacao()

    def _redesenhar_fotos(self) -> None:
        if self.imagem_a is not None:
            self.visor_a.mostrar(self.imagem_a)
            if self.alinhar.get() and self.pontos_a is not None:
                self.visor_a.marcar_pontos(self.pontos_a, "#1565c0")
        if self.imagem_b is not None:
            self.visor_b.mostrar(self.imagem_b)
            if self.alinhar.get() and self.pontos_b is not None:
                self.visor_b.marcar_pontos(self.pontos_b, "#ef6c00")

    def restaurar_pontos(self) -> None:
        if self.imagem_a is not None and self.pontos_iniciais_a is not None:
            self.pontos_a = list(self.pontos_iniciais_a)
            self.proximo_a = 0
        if self.imagem_b is not None and self.pontos_iniciais_b is not None:
            self.pontos_b = list(self.pontos_iniciais_b)
            self.proximo_b = 0
        self._redesenhar_fotos()
        self._atualizar_indicacao()

    def _clicar_a(self, x: float, y: float) -> None:
        if not self.alinhar.get() or self.imagem_a is None or self.pontos_a is None:
            return
        self.pontos_a[self.proximo_a] = (x, y)
        self.proximo_a = (self.proximo_a + 1) % 3
        self._redesenhar_fotos()
        self._atualizar_indicacao()

    def _clicar_b(self, x: float, y: float) -> None:
        if not self.alinhar.get() or self.imagem_b is None or self.pontos_b is None:
            return
        self.pontos_b[self.proximo_b] = (x, y)
        self.proximo_b = (self.proximo_b + 1) % 3
        self._redesenhar_fotos()
        self._atualizar_indicacao()

    def _gerar(self, mostrar_avisos: bool = True) -> bool:
        if (
            self.imagem_a is None
            or self.imagem_b is None
            or self.pontos_a is None
            or self.pontos_b is None
        ):
            if mostrar_avisos:
                messagebox.showwarning("Aviso", "Carregue as duas fotos primeiro.")
            return False
        try:
            if self.alinhar.get():
                pontos_a, pontos_b = self.pontos_a, self.pontos_b
            else:
                pontos_a = pontos_padrao(self.imagem_a.largura, self.imagem_a.altura)
                pontos_b = pontos_padrao(self.imagem_b.largura, self.imagem_b.altura)
            self.resultado = morfismo(
                self.imagem_a,
                self.imagem_b,
                pontos_a,
                pontos_b,
                float(self.tempo.get()),
            )
        except ValueError as erro:
            if mostrar_avisos:
                messagebox.showerror("Pontos inválidos", str(erro))
            return False
        self.visor_resultado.definir_titulo(
            f"Resultado · t={float(self.tempo.get()):.2f}"
        )
        self.visor_resultado.mostrar(self.resultado)
        return True

    def aplicar(self) -> None:
        self._animacao += 1
        self._gerar()

    def animar(self) -> None:
        if (
            self.imagem_a is None
            or self.imagem_b is None
            or self.pontos_a is None
            or self.pontos_b is None
        ):
            messagebox.showwarning("Aviso", "Carregue as duas fotos primeiro.")
            return
        self._animacao += 1
        identificador = self._animacao
        total_quadros = 20 if self.alinhar.get() else 30

        def quadro(indice: int) -> None:
            if identificador != self._animacao or indice > total_quadros:
                return
            valor = indice / total_quadros
            self.tempo.set(valor)
            self.rotulo_tempo.config(text=f"{valor:.2f}")
            if self._gerar(False):
                self.after(80, quadro, indice + 1)

        quadro(0)

    def parar(self) -> None:
        self._animacao += 1


class Aplicacao(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Laboratório de Processamento de Imagens")
        self.geometry("1180x740")
        self.minsize(1020, 680)
        self.configure(bg="#f4f6f8")

        estilo = ttk.Style(self)
        if "clam" in estilo.theme_names():
            estilo.theme_use("clam")
        estilo.configure("TFrame", background="#f4f6f8")
        estilo.configure("TLabel", background="#f4f6f8", font=("Segoe UI", 10))
        estilo.configure("TButton", font=("Segoe UI", 9), padding=(8, 5))
        estilo.configure(
            "Destaque.TButton",
            foreground="white",
            background="#1769aa",
            font=("Segoe UI", 9, "bold"),
        )
        estilo.map("Destaque.TButton", background=[("active", "#0d5791")])
        estilo.configure("TNotebook", background="#f4f6f8", borderwidth=0)
        estilo.configure("TNotebook.Tab", font=("Segoe UI", 9), padding=(10, 6))
        estilo.configure("TCheckbutton", background="#f4f6f8")

        cabecalho = ttk.Frame(self, padding=(12, 10, 12, 2))
        cabecalho.pack(fill="x")
        ttk.Label(
            cabecalho,
            text="Laboratório de Processamento de Imagens",
            font=("Segoe UI", 15, "bold"),
        ).pack()
        ttk.Label(
            cabecalho,
        ).pack()

        abas = ttk.Notebook(self)
        abas.pack(fill="both", expand=True, padx=10, pady=10)
        abas.add(AbaFiltros(abas), text="1 · Filtros")
        abas.add(AbaOperacoes(abas), text="1 · Aritmética e lógica")
        abas.add(AbaMorfismo(abas), text="2 · Morfismo")
        abas.add(AbaIntensidade(abas), text="3 · Intensidade")
        abas.add(AbaHistograma(abas), text="4 · Histograma")
        abas.add(AbaMorfologia(abas), text="5 · Morfologia")


def executar() -> None:
    Aplicacao().mainloop()
