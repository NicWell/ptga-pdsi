"""Translação com deslocamentos em pixels; pixels fora da imagem são descartados."""
import cv2
import numpy as np
from math import isfinite


def transladar(imagem: np.ndarray, dx: float, dy: float) -> np.ndarray:
    if imagem is None or imagem.size == 0:
        raise ValueError("Imagem vazia ou inválida")
    if not (isfinite(dx) and isfinite(dy)):
        raise ValueError("Deslocamentos devem ser finitos")
    altura, largura = imagem.shape[:2]
    matriz = np.float64([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(imagem, matriz, (largura, altura))
