# Transformações Geométricas e Alinhamento de Imagens

Projeto 5 da disciplina **Processamento Digital de Sinais e Imagens (PDSI)**.

**Equipe:** Vitória Regina dos Santos Melo, Antônio Elvis Pinheiro Nascimento da Silva e Wellington Nicacio Gama Canuto.

O projeto usa Python, OpenCV e NumPy para transformar imagens e corrigir deformações geométricas quando há uma imagem de referência. A CLI executa rotação, translação, espelhamento e redimensionamento, além do alinhamento automático de duas imagens.

**Entrega final:** [Apresentação em PowerPoint](apresentacao/final/Transformacoes-Geometricas-e-Alinhamento.pptx) com 13 slides, quatro exemplos do COCO e notas de fala para cerca de 14 min 25 s.

## Resultados

A avaliação usou **200 fotos do COCO val2014**, com cinco deformações isoladas por foto: rotação, translação, redimensionamento, espelhamento e perspectiva. Foram avaliados **1.000 pares em cada variante**. O critério de acerto foi erro médio de reprojeção de até **3 px**, medido em uma grade de 16 pontos após normalizar o lado maior das imagens para 512 px. Rejeições e saídas acima do limiar contam como falhas.

| Variante de alinhamento | Acertos | Taxa de acerto | Tempo mediano | p95 |
|---|---:|---:|---:|---:|
| Direta | 791/1.000 | 79,1% | 15,9 ms | 24,8 ms |
| Direta e espelhada | 991/1.000 | 99,1% | 34,6 ms | 57,0 ms |

A segunda hipótese recuperou os 200 casos de espelhamento horizontal. Os tempos foram medidos com as imagens em memória em um AMD Ryzen 5 5600G. Os resultados descrevem deformações isoladas em pares derivados da mesma foto, com referência disponível. [Protocolo completo e resultados por deformação](docs/AVALIACAO_COCO.md)

## Como funciona

- **Rotação e translação** usam matrizes afins, interpolação linear e bordas pretas no quadro de saída.
- **Espelhamento** permuta as posições dos pixels nos eixos selecionados.
- **Redimensionamento** oferece vizinho mais próximo, interpolação linear, cúbica e por área.
- **Alinhamento** extrai pontos e descritores ORB, compara os descritores pela distância de Hamming, filtra as correspondências e estima uma homografia com RANSAC. A homografia leva a imagem móvel ao quadro da referência. Com a opção de espelhamento, o algoritmo testa as duas orientações e seleciona a solução válida com mais correspondências aceitas pelo RANSAC.

## Como executar

Na raiz do repositório, em Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Se a ativação estiver bloqueada, substitua `python` nos comandos por `.\.venv\Scripts\python.exe`.

### Demonstração e testes

```powershell
python app.py demonstracao
python -m pytest -q
```

A demonstração gera imagens sintéticas e painéis em `resultados/demonstracao/`, incluindo `comparacao_alinhamento.png`. A suíte tem **108 testes** e roda com imagens sintéticas, sem baixar o COCO. [Guia da demonstração](docs/DEMONSTRACAO.md)

### Operações da CLI

Os exemplos abaixo usam as imagens geradas pela demonstração.

```powershell
python app.py rotacao --entrada resultados/demonstracao/original.png --angulo 30 --saida resultados/rotacionada.png
python app.py translacao --entrada resultados/demonstracao/original.png --dx 80 --dy 30 --saida resultados/transladada.png
python app.py espelhamento --entrada resultados/demonstracao/original.png --eixo horizontal --saida resultados/espelhada.png
python app.py redimensionamento --entrada resultados/demonstracao/original.png --largura 640 --altura 480 --saida resultados/redimensionada.png
python app.py alinhamento --referencia resultados/demonstracao/original.png --movel resultados/demonstracao/movel.png --considerar-espelho --saida resultados/alinhada.png
```

### Reprodução da avaliação COCO

```powershell
python -m src.avaliacao_coco --somente-direto --destino resultados/coco-direto
python -m src.avaliacao_coco --destino resultados/coco-duas-hipoteses
```

Na primeira execução, o script baixa as anotações oficiais (cerca de 253 MB) e os 200 JPEGs selecionados com semente 2026. As duas variantes reutilizam o mesmo cache em `imagens/originais/coco-val2014/`. Cada pasta de resultados contém `amostra.json` com os IDs, as fontes e as licenças, `casos.csv` com as tentativas, `resumo.json` com as métricas e painéis de exemplo. O Git ignora os arquivos baixados e os resultados gerados.

## Referências e créditos do COCO

**Dataset:** Microsoft COCO, divisão de validação de 2014 (`val2014`). [Site oficial e downloads](https://cocodataset.org/#download)

**Referência bibliográfica:** Lin, T.-Y. et al. *Microsoft COCO: Common Objects in Context*. Computer Vision – ECCV 2014, p. 740–755. [Artigo original](https://doi.org/10.1007/978-3-319-10602-1_48)

| ID COCO | Exemplo na apresentação | Autoria e foto original | Licença |
|---|---|---|---|
| 113461 | Espelhamento do cachorro | [Healey McFabulous](https://www.flickr.com/photos/hmcfabulous/6442951447/) | [CC BY-NC-SA 2.0](https://creativecommons.org/licenses/by-nc-sa/2.0/) |
| 556157 | Perspectiva da pipa | [Patrick Byrne](https://www.flickr.com/photos/pbyrne/528663474/) | [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/) |
| 528364 | Rotação do trem | [Danumurthi Mahendra](https://www.flickr.com/photos/dmahendra/9719161750/) | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) |
| 426202 | Translação do relógio | [Michael Coghlan](https://www.flickr.com/photos/mikecogh/7341106464/) | [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/) |

As versões deformadas e alinhadas nos slides são derivadas das fotos creditadas e seguem as licenças indicadas na tabela. O código tem sua própria [licença](LICENSE).

## Organização do repositório

| Caminho | Conteúdo |
|---|---|
| [`app.py`](app.py) | Interface de linha de comando |
| [`src/`](src/) | Transformações, alinhamento, demonstração e avaliação |
| [`tests/`](tests/) | Testes automatizados |
| [`imagens/`](imagens/README.md) | Catálogo local e instruções do experimento piloto |
| [`docs/`](docs/) | Protocolos, metodologia de testes e guias |
| [`CONTEXTO_PROJETO.md`](CONTEXTO_PROJETO.md) | Histórico e decisões da equipe |
