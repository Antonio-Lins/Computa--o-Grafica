# Projeto de Computação Gráfica — Unidade I

Aplicação didática em Python/Pygame para a disciplina de Computação Gráfica da UEPB. O projeto reúne, numa única interface, os cinco itens do enunciado de 12/07/2026.

Os algoritmos avaliados foram implementados diretamente. A aplicação não usa `pygame.draw.line`, `pygame.draw.circle` nem `pygame.transform` para substituir rasterização, recorte ou transformação de imagens. Linhas e arestas são ativadas pixel a pixel pelo nosso Bresenham; recursos do Pygame são usados somente na interface, como painéis, eixos, bordas e pontos de controle.

## Funcionalidades

1. Rasterização e seções cônicas

   - reta DDA;
   - reta por Ponto Médio/Bresenham nos oito oitantes;
   - circunferência por equação explícita, método trigonométrico e Ponto Médio;
   - simetria de ordem 8 nas três circunferências;
   - elipse por Ponto Médio, com as duas regiões do algoritmo;
   - elipse, parábola e hipérbole como seções cônicas.

2. Recorte

   - Cohen–Sutherland com a convenção de outcodes da aula G5;
   - janela lógica `200×200`, com outcodes e coordenadas dos pontos de interseção exibidos;
   - linha maior que a diagonal da janela, centrada e girando no sentido horário;
   - Sutherland–Hodgman para recortador convexo;
   - Weiler–Atherton em rotina própria, capaz de devolver múltiplos polígonos.

3. Transformações e visualização

   - composição 2D com matrizes homogêneas 3×3;
   - composição 3D com matrizes homogêneas 4×4;
   - translação, escala, rotação, cisalhamento e reflexão em X, Y, na origem ou em `y=x`, em 2D;
   - translação, escala, rotações X/Y/Z, cisalhamento com seis coeficientes e reflexão nos planos XY/YZ/XZ, em 3D;
   - cubo fora da origem e projeção paralela isométrica;
   - triedro X/Y/Z visível e direção de visão isométrica `(1,1,1)` indicada na interface;
   - operações locais feitas em torno do centro atual: o programa compõe internamente `T(-C) → M → T(C)` e exibe somente o resultado;
   - fluxo Mundo → NDC → Viewport;
   - recorte de retas/polígonos somente depois do mapeamento para a viewport.

4. Transformações de imagem

   - escala, translação, reflexão horizontal/vertical, cisalhamento e rotação;
   - seleção das imagens fornecidas `Airplane.pgm`, `lena.pgm`, `Lenag.pgm` e `Lenasalp.pgm`;
   - mapeamento inverso com vizinho mais próximo;
   - caixa de saída recalculada para não cortar pixels após a transformação.

O arquivo PBM do caractere permanece apenas como contingência caso os quatro arquivos PGM não sejam encontrados.

5. Bézier cúbica

   - quatro pontos de controle editáveis com o mouse;
   - avaliação pela base de Bernstein;
   - interpolação exata de `P0` em `t=0` e `P3` em `t=1`.

## Requisitos

- Python 3.10 ou superior;
- Pygame 2.6 ou superior.

No Windows/PowerShell:

```powershell
python -m venv .venv-win
.\.venv-win\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Execução

```powershell
python main.py
```

Na tela principal, pressione `1` a `5` para abrir um item. `Esc` retorna ao menu.

### Controles

| Tela | Controles |
|---|---|
| Item 1 | `←/→` alterna os algoritmos; clique nos campos, digite coordenadas e medidas e confirme com `Enter` |
| Item 2 | `Tab` alterna as três rotinas; `Espaço` pausa; `R` reinicia o ângulo |
| Item 3 | `Tab` alterna 2D/3D; clique ou use `←/→` para escolher a operação; `↑/↓` alterna eixos/planos de reflexão; `Enter` confirma o campo; depois clique em `Adicionar` ou pressione `Enter` novamente para incluir a transformação; `Backspace` desfaz; `C` limpa |
| Item 4 | `I` ou os botões `< >` troca a imagem; `←/→` escolhe o operador; na reflexão, clique em Horizontal/Vertical ou use `↑/↓`; nos demais operadores, digite os parâmetros e confirme com `Enter` |
| Item 5 | selecione `P0…P3` e digite `x/y`, ou arraste o ponto; `+/-` muda a amostragem; `R` restaura |

No Item 3, a ordem exibida na faixa inferior é a ordem efetiva de aplicação. Como o objeto começa fora da origem, toda operação diferente de translação usa o centro atual `C` como pivô: primeiro leva `C` à origem, aplica a matriz e retorna `C` ao lugar. As etapas auxiliares são apenas parte da matriz composta e não aparecem como movimentos na tela. Escala não uniforme e rotação em ordens invertidas demonstram que a composição não é comutativa.

## Testes

O núcleo matemático não depende de uma janela e é testado com a biblioteca padrão `unittest`:

```powershell
python -m unittest discover -s tests -v
```

O teste de integração renderiza menu e itens com o driver de vídeo virtual:

```powershell
python main.py --smoke-test
```

Os testes cobrem os oito oitantes nos dois algoritmos de reta, conectividade, simetrias, elipses excêntricas, outcodes, aceitação/rejeição, tangências e interseções de clipping, ordem de matrizes, cisalhamento 3D, projeção isométrica, transformações de imagem e extremos da Bézier.

## Executável Windows

Execute:

```powershell
.\build_windows.bat
```

O script instala as dependências de empacotamento e usa `ProjetoComputacaoGrafica.spec`. Se a construção terminar com sucesso, o arquivo estará em:

```text
dist\ProjetoComputacaoGrafica.exe
```

Nesta entrega local, o executável foi gerado e validado com `--smoke-test` (código de saída 0):

```text
dist\ProjetoComputacaoGrafica.exe
SHA-256: 90B98090068317041CEC164BA89AE2934DE158594F401114AAC0E961BA2318E7
```

A pasta `dist/` não é versionada por padrão. Depois de clonar ou mover somente os fontes, execute novamente `build_windows.bat` e confirme a presença do arquivo antes da entrega.

## Estrutura

```text
main.py                         entrada da aplicação
cg/
  retas.py                      DDA e Ponto Médio nos oito oitantes
  circunferencias.py            três métodos e simetria 8
  elipse.py / conicas.py        elipse, parábola e hipérbole
  clipping.py                   os três algoritmos de recorte
  coordenadas.py                Mundo, NDC, viewport e tela
  matrizes.py                   produto e composição
  transformacoes2d.py           matrizes homogêneas 3×3
  transformacoes3d.py           matrizes homogêneas 4×4
  projecoes.py                  cubo e isométrica
  transformacoes_imagem.py      transformação raster por inversão
  bezier.py                     Bézier cúbica
  ui.py                         interface Pygame integrada
assets/                         imagem binária de demonstração
images/                         quatro imagens PGM fornecidas para o Item 4
docs/                           algoritmos, matriz de requisitos e roteiro
tests/                          testes automatizados
```

Detalhes matemáticos e pseudocódigos estão em [docs/ALGORITMOS.md](docs/ALGORITMOS.md). Para a apresentação, consulte [docs/ROTEIRO_DEMONSTRACAO.md](docs/ROTEIRO_DEMONSTRACAO.md).

## Materiais usados

A implementação foi conferida contra o enunciado oficial, as aulas G1–G6, o livro *Computer Graphics with OpenGL* (Hearn, Baker e Carithers), a apostila da USP e o livro *Processamento Digital de Imagens* (Ogê Marques Filho e Hugo Vieira Neto).

## Integrantes

- Antônio da Silva Lins
- Gabriel Trigueiro Fernandes
- José Eudson de Almeida Cordeiro
