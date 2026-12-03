# Transformações Geométricas e Alinhamento de Imagens

Projeto acadêmico da disciplina **Processamento Digital de Sinais e Imagens** (PDSI).

**Equipe:** Vitória Regina dos Santos Melo, Antônio Elvis Pinheiro Nascimento da Silva e Wellington Nicacio Gama Canuto.

## Escopo

- Rotação, translação, espelhamento e redimensionamento de imagens.
- Registro/alinhamento de duas imagens com ORB, correspondência de descritores, RANSAC e homografia (protótipo sujeito a testes).
- Comparação da imagem de entrada com os resultados.

O enunciado original pede Python, OpenCV, operações geométricas e alinhamento, com apresentação de acompanhamento e final de **10–15 min** cada, e apresentação e repositório como entregáveis. Segundo o esclarecimento em aula relatado pelo integrante, a avaliação deve usar cerca de 200 imagens COCO e medir acerto e tempo da correção geométrica.

## Preparação (Windows PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Se a política de execução impedir a ativação, use diretamente ` .\.venv\Scripts\python.exe ` em vez de ativar a venv.

## Execução

Para gerar todos os exemplos sintéticos e comparações sem baixar imagens:

```powershell
python app.py demonstracao
```

Abra os painéis `comparacao_*.png` em `resultados/demonstracao/`.
O [guia da demonstração](docs/DEMONSTRACAO.md) explica o conteúdo e as limitações.
O acompanhamento foi confirmado pelo integrante para **19/11/2026**.

```powershell
python app.py rotacao --entrada caminho/para/imagem.jpg --angulo 30 --saida resultados/rotacionada.png
python app.py translacao --entrada caminho/para/imagem.jpg --dx 80 --dy 30 --saida resultados/transladada.png
python app.py espelhamento --entrada caminho/para/imagem.jpg --eixo horizontal --saida resultados/espelhada.png
python app.py redimensionamento --entrada caminho/para/imagem.jpg --largura 640 --altura 480 --saida resultados/redimensionada.png
python app.py alinhamento --referencia caminho/para/ref.jpg --movel caminho/para/movel.jpg --saida resultados/alinhada.png
python -m pytest -q
```

O comando de alinhamento necessita duas imagens da mesma cena, com sobreposição e pontos característicos suficientes. Caso não haja correspondências adequadas, o script informa o erro.
Acrescente `--considerar-espelho` para testar também a hipótese de espelhamento horizontal.

Para executar a avaliação em **200 fotos e 1.000 pares**:

```powershell
python -m src.avaliacao_coco
```

A variante com duas hipóteses acertou **991/1.000 casos (99,1%)**, com tempo
mediano de **34,6 ms** na máquina de teste. Veja o protocolo, as falhas e a
comparação com o alinhamento direto na [avaliação em lote](docs/AVALIACAO_COCO.md).

### Fonte das imagens

O experimento usa 200 fotografias da divisão **val2014** do
[Microsoft COCO](https://cocodataset.org/#download). Cada original serve como
referência para cinco deformações geométricas geradas pelo projeto. Cite
Lin et al., *Microsoft COCO: Common Objects in Context*, ECCV 2014.
[Artigo do dataset](https://doi.org/10.1007/978-3-319-10602-1_48)

O comando gera `amostra.json` em `resultados/coco-lote/` com os IDs, os
links de origem e as licenças individuais. Os arquivos originais baixados
ficam no cache local, fora do Git. Os quatro exemplos da apresentação
têm créditos na [documentação do experimento](docs/AVALIACAO_COCO.md#créditos-das-fotos-da-apresentação).

Para reproduzir o experimento com duas fotografias do COCO val2014, coloque os
originais indicados no [catálogo](imagens/catalogo.json) em `imagens/originais/`
e execute:

```powershell
python -m src.experimento_coco
```

O comando gera os painéis e o resumo em `resultados/coco/`. Consulte os
[resultados e o procedimento](imagens/README.md#reproduzir-o-teste-com-o-coco-val2014).

## Organização

- `src/`: implementações reutilizáveis.
- `app.py`: interface inicial por linha de comando (CLI).
- `tests/`: testes automatizados sintéticos.
- `imagens/`: [banco local e catálogo de amostras](imagens/README.md); as mídias são **não versionadas** por padrão.
- `resultados/`: saídas geradas, não versionadas.
- `docs/`: contexto, metodologia e acompanhamento.
- `AGENTS.md`: instruções de trabalho para o Codex.

## Situação atual

Os testes sintéticos cobrem transformações conhecidas, formatos cinza/BGR/BGRA
nas operações básicas e alinhamento com translação, rotação e perspectiva.
A execução de 02/12/2026 passou em **108 testes**. Consulte a
[metodologia e os limites dos testes](docs/TESTES_SINTETICOS.md).

**Protótipo funcional:** operações geométricas, alinhamento pela CLI,
demonstração sintética e experimento local com duas amostras COCO val2014.
Nos quatro pares controlados, o erro absoluto médio caiu após o alinhamento.
O experimento também registra reprojeção e tempo. O controle com cenas distintas
foi rejeitado. A validação com duas capturas
sobrepostas da mesma cena segue pendente.

O guia do código atualizado com o experimento COCO fica localmente em
`output/pdf/guia-do-codigo-pdsi.pdf`. O Git ignora esse diretório.

## Apresentação final

A [apresentação final em PowerPoint](apresentacao/final/Transformacoes-Geometricas-e-Alinhamento.pptx)
inclui quatro exemplos visuais do lote, os resultados do experimento e notas
de fala para aproximadamente 14 minutos e 25 segundos. Para uma demonstração, execute
`python app.py demonstracao` e abra `resultados/demonstracao/comparacao_alinhamento.png`.

Consulte [`CONTEXTO_PROJETO.md`](CONTEXTO_PROJETO.md) para decisões, integrantes, fontes e histórico, e [`AGENTS.md`](AGENTS.md) para orientar assistência por IA.
