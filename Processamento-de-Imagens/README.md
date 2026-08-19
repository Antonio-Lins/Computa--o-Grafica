# Laboratório de Processamento de Imagens

Implementação das cinco questões do arquivo `projeto_imagem_2026_1.docx`, usando apenas Python e Tkinter. Os algoritmos processam os pixels diretamente; não há OpenCV, Pillow, NumPy, scikit-image ou funções equivalentes.

## Como executar

É necessário ter Python 3 com Tkinter, que já acompanha a instalação comum do Python no Windows.

```powershell
cd Processamento-de-Imagens
python main.py
```

No Windows, também é possível abrir `executar.bat`.

Para conferir os algoritmos:

```powershell
python -m unittest discover -s tests -v
python main.py --smoke-test
```

## Correspondência com o enunciado

| Questão | Implementação |
|---|---|
| 1 | Oito filtros da aula 9; soma, subtração, multiplicação e divisão; OR, AND e XOR |
| 2 | Morfismo dependente de `t`, animação de `0` a `1` e alinhamento afim opcional por três pontos |
| 3 | Negativo, gamma com `c=1` e `0≤γ≤1`, logarítmica, sigmoide geral, faixa dinâmica e linear |
| 4 | Equalização de `lena.pgm`, exibindo imagens e histogramas original/equalizado |
| 5 | Dilatação, erosão, abertura, fechamento, hit-or-miss, fronteiras interna/externa, gradiente, top-hat e bottom-hat |

O hit-or-miss aparece apenas no modo binário porque é assim que o operador é definido na aula 10. Os demais operadores estão disponíveis nos modos binário e nível de cinza.

## Imagens e demonstração

As quatro imagens fornecidas estão em `imagens/`:

- Média: `Lenag.pgm`
- Mediana: `Lenasalp.pgm`
- Realce: `lena.pgm` ou `Airplane.pgm`
- Aritmética e lógica: `lena.pgm` e `Airplane.pgm`
- Histograma: `lena.pgm`
- Morfologia binária: `Lenasalp.pgm` binarizada e exibida antes da operação
- Morfologia em nível de cinza: qualquer uma das imagens PGM

As fotos `retrato_crianca.pgm` e `retrato_adulto.pgm` estão prontas para o morfismo. Use o botão `Usar as duas fotos do projeto` e depois `Animar rápido 0 → 1`.

Os pontos coloridos não são uma exigência literal do enunciado. Eles são um ajuste opcional para aproximar olhos e rosto quando as fotos não estão alinhadas. Por padrão ficam desativados e não aparecem. A animação usa uma prévia de até 300 pixels no maior lado, redimensionada pelo próprio código, para manter a execução rápida sem recorrer a bibliotecas de imagem.

Parâmetros úteis para a apresentação:

- média e mediana: janela `3`;
- alto reforço: `A = 1.5`;
- gamma: `γ = 0.5`;
- logarítmica: `a = 45`;
- sigmoide: `w = 127` e `σ = 25`, como no exemplo da aula;
- faixa dinâmica: `w_target = 64`;
- linear: `a = 1.2` e `b = 0`;
- morfologia binária: limiar `128`, quadrado `3×3`.

Na morfologia binária, o objeto é preto, seguindo a representação de conjuntos e o exemplo PBM da aula 10.

## Organização

```text
main.py                 entrada do programa
pdi/modelo.py           estrutura da imagem
pdi/arquivos.py         PGM/PBM e gravação PGM/PNG
pdi/filtros.py          filtros da aula 9
pdi/operacoes.py        aritmética e lógica
pdi/intensidade.py      transformações ponto a ponto
pdi/histograma.py       histograma e equalização
pdi/morfologia.py       operadores da aula 10
pdi/morfismo.py         deformação e morfismo
pdi/interface.py        interface Tkinter
tests/                  testes automatizados
imagens/                arquivos fornecidos
```
