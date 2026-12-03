"""Registro ORB/RANSAC real em textura sintética com semente fixa."""
import cv2
import numpy as np
import pytest
from src.alinhamento import alinhar, estimar_homografia
from src.demonstracao import criar_cena


@pytest.fixture
def textura():
    # Dimensão suficiente para pontos ORB longe da margem de exclusão.
    return np.random.default_rng(2026).integers(0, 256, (256, 256), dtype=np.uint8)


@pytest.mark.parametrize('dx,dy', [(0, 0), (8, -6), (-7, 5)])
def test_recupera_translacao(textura, dx, dy):
    cv2.setRNGSeed(2026)
    movel = np.zeros_like(textura)
    # Construção por índices, independente das funções do projeto.
    for y in range(256):
        for x in range(256):
            if 0 <= x + dx < 256 and 0 <= y + dy < 256:
                movel[y + dy, x + dx] = textura[y, x]
    original = movel.copy()
    alinhada = alinhar(textura, movel)
    assert alinhada.shape == textura.shape
    assert alinhada.dtype == textura.dtype
    regiao = np.s_[32:-32, 32:-32]
    erro = np.mean(np.abs(alinhada[regiao].astype(float) - textura[regiao]))
    assert erro < 15, f'Erro absoluto médio na região comum: {erro:.2f}'
    if dx or dy:
        antes = np.mean(np.abs(movel[regiao].astype(float) - textura[regiao]))
        assert erro < antes * 0.25
    np.testing.assert_array_equal(movel, original)


@pytest.mark.parametrize('lado', ['referencia', 'movel'])
@pytest.mark.parametrize('entrada', [None, np.empty((0, 5), dtype=np.uint8)])
def test_imagem_invalida(textura, lado, entrada):
    imagens = {'referencia': textura, 'movel': textura}
    imagens[lado] = entrada
    with pytest.raises(ValueError, match='Imagens inv'):
        alinhar(**imagens)


@pytest.mark.parametrize('lado', ['referencia', 'movel'])
def test_sem_textura(textura, lado):
    imagens = {'referencia': textura, 'movel': textura}
    imagens[lado] = np.zeros_like(textura)
    with pytest.raises(ValueError, match='Pontos caracter'):
        alinhar(**imagens)


def test_minimo_invalido(textura):
    with pytest.raises(ValueError, match='>= 4'):
        alinhar(textura, textura, minimo_correspondencias=3)


def test_correspondencias_insuficientes(textura):
    with pytest.raises(ValueError, match='Correspond'):
        alinhar(textura, textura, minimo_correspondencias=10000)


def test_formato_nao_suportado(textura):
    with pytest.raises(ValueError, match='Formato de imagem'):
        alinhar(textura, np.zeros((256, 256, 2), dtype=np.uint8))


@pytest.mark.parametrize("movimento", ["rotacao", "perspectiva"])
def test_reprojeta_grade_independente(movimento):
    referencia = criar_cena()
    if movimento == "rotacao":
        matriz = np.vstack([cv2.getRotationMatrix2D((159.5, 159.5), 15, 1), [0, 0, 1]])
    else:
        cantos = np.float32([[0, 0], [319, 0], [319, 319], [0, 319]])
        matriz = cv2.getPerspectiveTransform(
            cantos, np.float32([[12, 15], [298, 6], [314, 302], [10, 312]])
        )
    movel = cv2.warpPerspective(referencia, matriz, (320, 320))
    cv2.setRNGSeed(2026)
    estimada = estimar_homografia(referencia, movel)
    grade = np.float64([[[x, y]] for x in (64, 128, 192, 256) for y in (64, 128, 192, 256)])
    reprojetada = cv2.perspectiveTransform(cv2.perspectiveTransform(grade, matriz), estimada)
    assert np.linalg.norm(reprojetada - grade, axis=2).max() < 3


@pytest.mark.parametrize("matriz,inliers", [(np.zeros((3, 3)), None), (np.eye(3), 4)])
def test_rejeita_homografia_sem_suporte(textura, monkeypatch, matriz, inliers):
    def estimacao(origem, destino, metodo, limiar):
        mascara = np.ones((len(origem), 1), dtype=np.uint8)
        if inliers is not None:
            mascara[inliers:] = 0
        return matriz, mascara

    monkeypatch.setattr(cv2, "findHomography", estimacao)
    with pytest.raises(ValueError, match="Homografia degenerada ou com suporte insuficiente"):
        alinhar(textura, textura)


@pytest.mark.parametrize("espelhada", [False, True])
def test_alinhamento_com_hipotese_de_espelho(textura, espelhada):
    movel = cv2.flip(textura, 1) if espelhada else textura.copy()
    alinhada = alinhar(textura, movel, considerar_espelho=True)
    np.testing.assert_array_equal(alinhada, textura)
