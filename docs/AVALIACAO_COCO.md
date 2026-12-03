# Avaliação em lote no COCO val2014

A finalidade relatada após a reunião com o professor foi aplicar correção
geométrica e avaliar o desempenho sobre cerca de 200 imagens do COCO. A
equipe confirmou que a menção a placas de veículos ilustrava a aplicação.
O experimento usa pares de uma referência e uma versão deformada.

## Reprodução

Na raiz do projeto, com o ambiente Python preparado conforme o README:

```powershell
python -m src.avaliacao_coco --somente-direto --destino resultados/coco-direto
python -m src.avaliacao_coco --destino resultados/coco-duas-hipoteses
```

O primeiro comando busca as anotações oficiais (cerca de 253 MB) e os 200
JPEGs se o cache estiver vazio. Anotações e imagens vêm do
[COCO val2014](https://github.com/cocodataset/cocodataset.github.io/blob/master/dataset/download.htm).
O segundo comando reutiliza o cache. A amostra é sorteada sem reposição,
com semente 2026, sobre os IDs ordenados das imagens com lado menor de pelo
menos 256 px e licença COCO entre 1 e 6 (Creative Commons). O arquivo
`amostra.json` registra os IDs, as páginas de origem e as licenças.
O CSV registra cada tentativa e o JSON agrega as métricas. O PNG de exemplo
de cada tipo e desfecho é salvo localmente. As mídias ficam fora do Git.

## Metodologia da equipe

Cada imagem é normalizada para 512 px no lado maior, preservando a proporção.
O lote contém 1.000 pares, cinco por referência:

| Deformação aplicada | Parâmetro |
|---|---|
| Rotação | +15° em torno do centro |
| Translação | +8% da largura em x e −6% da altura em y |
| Redimensionamento | 80% de cada dimensão, interpolação por área |
| Espelhamento | Horizontal |
| Perspectiva | Deslocamentos fixos e proporcionais dos quatro cantos |

O alinhamento recebe a referência e a versão deformada. A matriz conhecida
só entra na avaliação. A grade de 16 pontos é projetada pela matriz aplicada
e, na volta, pela homografia estimada. Um caso é acerto quando a distância
média à grade original é de até **3 px**. A taxa inclui todas as tentativas,
inclusive rejeições e saídas fora do limiar. O limiar é uma decisão do
protocolo da equipe.

As duas variantes avaliam exatamente os mesmos pares. A variante com duas
hipóteses testa a móvel diretamente e após um espelhamento horizontal.
Vence a homografia válida com mais correspondências aceitas pelo RANSAC.
Em caso de empate, prevalece a hipótese direta. Quando a hipótese de espelho
vence, a reflexão é composta com a homografia antes da reamostragem.

O tempo cobre alinhamento e reamostragem com as imagens em memória, com
uma medição por par e por variante. Exclui download, leitura, degradação,
cálculo das métricas e salvamento. Mediana e p95 incluem todas as tentativas.

## Resultados medidos

| Deformação | Direto, acertos/200 | Duas hipóteses, acertos/200 | Duas hipóteses, mediana |
|---|---:|---:|---:|
| Rotação | 198 | 198 | 36,3 ms |
| Translação | 198 | 198 | 34,7 ms |
| Redimensionamento | 197 | 197 | 31,3 ms |
| Espelhamento | 0 | 200 | 36,1 ms |
| Perspectiva | 198 | 198 | 35,3 ms |

| Variante | Acertos | Rejeitados | Fora do limiar | Mediana | p95 |
|---|---:|---:|---:|---:|---:|
| Direta | 791/1.000 (79,1%) | 176 | 33 | 15,9 ms | 24,8 ms |
| Duas hipóteses | 991/1.000 (99,1%) | 0 | 9 | 34,6 ms | 57,0 ms |

Medição local em AMD Ryzen 5 5600G, OpenCV 4.14.0 e NumPy 2.5.4. Os resultados
cobrem deformações isoladas e conhecidas, aplicadas a uma cópia de cada
foto. O procedimento pressupõe referência disponível. A taxa observada tem
como unidade o par, com cinco pares correlacionados por foto. O desempenho
sob combinações de deformações, desfoque e capturas independentes permanece
fora desta avaliação.

## Créditos das fotos da apresentação

Os slides mostram a referência normalizada, uma versão deformada pelo
projeto e a saída do alinhamento. As duas versões processadas derivam da
foto original e são disponibilizadas sob os termos da licença indicada na
tabela. O código do repositório segue sua própria licença.

| ID COCO val2014 | Exemplo | Autoria e foto original | Licença da foto e dos derivados exibidos |
|---|---|---|---|
| 113461 | Espelhamento corrigido, erro < 0,01 px | [Healey McFabulous, *Hambone Holiday Exhaustion*](https://www.flickr.com/photos/hmcfabulous/6442951447/) | [CC BY-NC-SA 2.0](https://creativecommons.org/licenses/by-nc-sa/2.0/) |
| 556157 | Perspectiva fora do limiar, erro 13,57 px | [Patrick Byrne, *It's a Bird ...*](https://www.flickr.com/photos/pbyrne/528663474/) | [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/) |
| 528364 | Rotação corrigida, erro 0,17 px | [Danumurthi Mahendra, *Economy Trains No More*](https://www.flickr.com/photos/dmahendra/9719161750/) | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) |
| 426202 | Translação corrigida, erro 0,41 px | [Michael Coghlan, *10.35 in the Suburbs*](https://www.flickr.com/photos/mikecogh/7341106464/) | [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/) |

Referência do dataset: Lin, T.-Y. et al. *Microsoft COCO: Common Objects in
Context*. ECCV 2014, p. 740–755. [Artigo original](https://doi.org/10.1007/978-3-319-10602-1_48)
