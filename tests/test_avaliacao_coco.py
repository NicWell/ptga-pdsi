import cv2
import numpy as np
import pytest

from src.avaliacao_coco import avaliar, casos, resumir


@pytest.mark.parametrize("deslocamento,status", [(3, "acerto"), (4, "erro_geometrico")])
def test_limiar_de_reprojecao(deslocamento, status):
    referencia = np.zeros((256, 256), dtype=np.uint8)
    matriz = np.eye(3)
    estimada = matriz.copy()
    estimada[0, 2] = deslocamento
    resultado, _ = avaliar(referencia, referencia, matriz, lambda *_: estimada)
    assert resultado["reprojecao_px"] == deslocamento
    assert resultado["status"] == status


def test_rejeicao_conta_no_denominador():
    referencia = np.zeros((256, 256), dtype=np.uint8)
    resultado, alinhada = avaliar(referencia, referencia, np.eye(3))
    assert alinhada is None
    assert resultado["status"] == "rejeitado"
    assert resumir([resultado])["taxa_acerto_pct"] == 0


def test_matriz_do_espelhamento_horizontal():
    referencia = np.arange(100, dtype=np.uint8).reshape(10, 10)
    movel, matriz = {nome: (imagem, matriz) for nome, imagem, matriz in casos(referencia)}["espelhamento"]
    np.testing.assert_array_equal(movel, cv2.warpPerspective(referencia, matriz, (10, 10)))
