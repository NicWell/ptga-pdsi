"""Avalia a recuperação de deformações geométricas em pares COCO val2014."""
import argparse
import csv
import json
import random
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from shutil import copyfileobj
from time import perf_counter
from urllib.request import urlopen
from zipfile import ZipFile

import cv2
import numpy as np

from .alinhamento import estimar_com_hipotese_de_espelho, estimar_homografia
from .demonstracao import montar_painel
from .espelhamento import espelhar
from .redimensionamento import redimensionar
from .rotacao import rotacionar
from .translacao import transladar

COCO = "https://s3.amazonaws.com/images.cocodataset.org"
SEMENTE = 2026
LIMIAR_PX = 3.0


def obter(url, caminho):
    if not caminho.exists():
        temporario = caminho.with_suffix(".part")
        try:
            with urlopen(url, timeout=30) as resposta, temporario.open("wb") as arquivo:
                copyfileobj(resposta, arquivo)
            temporario.replace(caminho)
        finally:
            temporario.unlink(missing_ok=True)
    return caminho


def selecionar(pasta, quantidade):
    pasta.mkdir(parents=True, exist_ok=True)
    anotacoes = obter(f"{COCO}/annotations/annotations_trainval2014.zip", pasta / "anotacoes.zip")
    with ZipFile(anotacoes) as arquivo:
        dados = json.loads(arquivo.read("annotations/captions_val2014.json"))
    licencas = {item["id"]: item for item in dados["licenses"]}
    elegiveis = sorted((item for item in dados["images"]
                        if min(item["width"], item["height"]) >= 256
                        and item["license"] in range(1, 7)), key=lambda item: item["id"])
    amostra = random.Random(SEMENTE).sample(elegiveis, quantidade)
    with ThreadPoolExecutor(max_workers=8) as executor:
        caminhos = list(executor.map(
            lambda item: obter(f"{COCO}/val2014/{item['file_name']}", pasta / item["file_name"]),
            amostra,
        ))
    manifestos = [{**item, "dados_licenca": licencas[item["license"]]} for item in amostra]
    return manifestos, caminhos


def casos(referencia):
    h, w = referencia.shape[:2]
    tamanho = w, h
    centro = (w - 1) / 2, (h - 1) / 2
    dx, dy = round(.08 * w), -round(.06 * h)
    yield "rotacao", rotacionar(referencia, 15), np.vstack([
        cv2.getRotationMatrix2D(centro, 15, 1), [0, 0, 1],
    ])
    yield "translacao", transladar(referencia, dx, dy), np.array([
        [1, 0, dx], [0, 1, dy], [0, 0, 1],
    ], dtype=float)
    largura, altura = round(w * .8), round(h * .8)
    sx, sy = largura / w, altura / h
    yield "redimensionamento", redimensionar(referencia, largura, altura, "area"), np.array([
        [sx, 0, (sx - 1) / 2], [0, sy, (sy - 1) / 2], [0, 0, 1],
    ])
    yield "espelhamento", espelhar(referencia), np.array([
        [-1, 0, w - 1], [0, 1, 0], [0, 0, 1],
    ], dtype=float)
    cantos = np.float32([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]])
    recuo = np.float32([[.04*w, .05*h], [-.06*w, .02*h], [-.02*w, -.05*h], [.03*w, -.02*h]])
    matriz = cv2.getPerspectiveTransform(cantos, cantos + recuo)
    yield "perspectiva", cv2.warpPerspective(referencia, matriz, tamanho), matriz


def avaliar(referencia, movel, matriz, estimador=estimar_com_hipotese_de_espelho):
    h, w = referencia.shape[:2]
    cv2.setRNGSeed(SEMENTE)
    inicio = perf_counter()
    alinhada = None
    try:
        estimada = estimador(referencia, movel)
        alinhada = cv2.warpPerspective(movel, estimada, (w, h))
    except ValueError as erro:
        return {"status": "rejeitado", "tempo_ms": (perf_counter() - inicio) * 1000,
                "reprojecao_px": None, "mensagem": str(erro)}, None
    tempo = (perf_counter() - inicio) * 1000
    grade = np.float64([[[x*w, y*h]] for x in (.2, .4, .6, .8) for y in (.2, .4, .6, .8)])
    grade_movel = cv2.perspectiveTransform(grade, matriz)
    reprojetada = cv2.perspectiveTransform(grade_movel, estimada)
    erro = float(np.linalg.norm(reprojetada - grade, axis=2).mean())
    status = "acerto" if erro <= LIMIAR_PX else "erro_geometrico"
    return {"status": status, "tempo_ms": tempo, "reprojecao_px": erro, "mensagem": ""}, alinhada


def resumir(linhas):
    tempos = [linha["tempo_ms"] for linha in linhas]
    erros = [linha["reprojecao_px"] for linha in linhas if linha["reprojecao_px"] is not None]
    acertos = sum(linha["status"] == "acerto" for linha in linhas)
    return {
        "casos": len(linhas), "acertos": acertos,
        "rejeitados": sum(linha["status"] == "rejeitado" for linha in linhas),
        "erros_geometricos": sum(linha["status"] == "erro_geometrico" for linha in linhas),
        "taxa_acerto_pct": 100 * acertos / len(linhas),
        "tempo_mediano_ms": float(np.median(tempos)),
        "tempo_p95_ms": float(np.percentile(tempos, 95)),
        "reprojecao_mediana_aceitos_pelo_algoritmo_px": float(np.median(erros)) if erros else None,
    }


def executar(pasta, destino, quantidade, somente_direto=False):
    amostra, caminhos = selecionar(pasta, quantidade)
    destino.mkdir(parents=True, exist_ok=True)
    (destino / "amostra.json").write_text(json.dumps(amostra, ensure_ascii=False, indent=2), encoding="utf-8")
    linhas = []
    exemplos = set()
    estimador = estimar_homografia if somente_direto else estimar_com_hipotese_de_espelho
    for item, caminho in zip(amostra, caminhos):
        referencia = cv2.imread(str(caminho), cv2.IMREAD_COLOR)
        if referencia is None:
            raise ValueError(f"Imagem COCO ilegível: {caminho}")
        h, w = referencia.shape[:2]
        escala = 512 / max(w, h)
        metodo = "area" if escala < 1 else "linear"
        referencia = redimensionar(referencia, round(w * escala), round(h * escala), metodo)
        for nome, movel, matriz in casos(referencia):
            resultado, alinhada = avaliar(referencia, movel, matriz, estimador)
            linhas.append({"id_coco": item["id"], "deformacao": nome, **resultado})
            chave = nome, resultado["status"]
            if chave not in exemplos:
                exemplos.add(chave)
                paineis = [("Referencia", referencia), ("Distorcida", movel)]
                if alinhada is not None:
                    paineis.append(("Alinhada", alinhada))
                caminho_painel = destino / f"{nome}_{resultado['status']}_{item['id']}.png"
                if not cv2.imwrite(str(caminho_painel), montar_painel(paineis, colunas=len(paineis))):
                    raise OSError(f"Falha ao salvar {caminho_painel}")
    with (destino / "casos.csv").open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=list(linhas[0]))
        escritor.writeheader()
        escritor.writerows(linhas)
    tipos = dict.fromkeys(linha["deformacao"] for linha in linhas)
    resumo = {"imagens": quantidade, "semente": SEMENTE, "limiar_px": LIMIAR_PX,
              "hipotese_de_espelho": not somente_direto,
              "opencv": cv2.__version__, "numpy": np.__version__, "total": resumir(linhas),
              "por_deformacao": {tipo: resumir([linha for linha in linhas if linha["deformacao"] == tipo])
                                 for tipo in tipos}}
    (destino / "resumo.json").write_text(json.dumps(resumo, indent=2), encoding="utf-8")
    return resumo


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path("imagens/originais/coco-val2014"))
    parser.add_argument("--destino", type=Path, default=Path("resultados/coco-lote"))
    parser.add_argument("--quantidade", type=int, default=200)
    parser.add_argument("--somente-direto", action="store_true",
                        help="Avalia a variante sem hipótese de espelhamento")
    args = parser.parse_args()
    if args.quantidade < 1:
        parser.error("--quantidade precisa ser positiva")
    resumo = executar(args.cache, args.destino, args.quantidade, args.somente_direto)
    print(json.dumps(resumo, indent=2))


if __name__ == "__main__":
    main()
