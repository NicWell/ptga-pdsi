"""Protótipo de alinhamento por ORB, matching Hamming e homografia RANSAC."""
import cv2
import numpy as np


def alinhar(referencia: np.ndarray, movel: np.ndarray, minimo_correspondencias: int = 10,
            *, considerar_espelho: bool = False) -> np.ndarray:
    """Retorna a imagem móvel alinhada às dimensões da referência.

    Requer cena comum e textura suficiente. Falhas são informadas por ValueError.
    """
    estimador = estimar_com_hipotese_de_espelho if considerar_espelho else estimar_homografia
    homografia = estimador(referencia, movel, minimo_correspondencias)
    altura, largura = referencia.shape[:2]
    return cv2.warpPerspective(movel, homografia, (largura, altura))


def estimar_homografia(referencia: np.ndarray, movel: np.ndarray, minimo_correspondencias: int = 10) -> np.ndarray:
    """Estima o mapeamento da imagem móvel para a referência."""
    homografia, _ = _estimar_com_suporte(referencia, movel, minimo_correspondencias)
    return homografia


def estimar_com_hipotese_de_espelho(referencia: np.ndarray, movel: np.ndarray,
                                   minimo_correspondencias: int = 10) -> np.ndarray:
    """Compara a hipótese direta e a de espelho pelo suporte ao RANSAC."""
    if referencia is None or movel is None or referencia.size == 0 or movel.size == 0:
        raise ValueError("Imagens inválidas")
    if minimo_correspondencias < 4:
        raise ValueError("Mínimo de correspondências deve ser >= 4")
    melhor = None
    maior_suporte = 0
    for espelhada in (False, True):
        candidata = cv2.flip(movel, 1) if espelhada else movel
        try:
            matriz, inliers = _estimar_com_suporte(referencia, candidata, minimo_correspondencias)
        except ValueError:
            continue
        if inliers > maior_suporte:
            if espelhada:
                matriz = matriz @ np.array([[-1, 0, movel.shape[1] - 1],
                                            [0, 1, 0], [0, 0, 1]], dtype=float)
            melhor, maior_suporte = matriz, inliers
    if melhor is None:
        raise ValueError("Sem homografia confiável nas hipóteses direta e espelhada")
    return melhor


def _estimar_com_suporte(referencia, movel, minimo_correspondencias):
    if referencia is None or movel is None or referencia.size == 0 or movel.size == 0:
        raise ValueError("Imagens inválidas")
    if minimo_correspondencias < 4:
        raise ValueError("Mínimo de correspondências deve ser >= 4")

    def cinza(img):
        if img.dtype != np.uint8:
            raise ValueError("Formato de imagem não suportado: ORB exige pixels de 8 bits")
        if img.ndim == 2:
            return img
        if img.ndim == 3 and img.shape[2] == 3:
            return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        if img.ndim == 3 and img.shape[2] == 4:
            return cv2.cvtColor(img, cv2.COLOR_BGRA2GRAY)
        raise ValueError("Formato de imagem não suportado")

    orb = cv2.ORB_create(nfeatures=2000)
    pontos_m, desc_m = orb.detectAndCompute(cinza(movel), None)
    pontos_r, desc_r = orb.detectAndCompute(cinza(referencia), None)
    if desc_m is None or desc_r is None:
        raise ValueError("Pontos característicos insuficientes para alinhamento")
    matcher = cv2.BFMatcher(cv2.NORM_HAMMING)
    pares = matcher.knnMatch(desc_m, desc_r, k=2)
    bons = [a for par in pares if len(par) == 2 for a, b in [par] if a.distance < 0.75 * b.distance]
    if len(bons) < minimo_correspondencias:
        raise ValueError(f"Correspondências insuficientes: {len(bons)}")
    origem = np.float32([pontos_m[m.queryIdx].pt for m in bons]).reshape(-1, 1, 2)
    destino = np.float32([pontos_r[m.trainIdx].pt for m in bons]).reshape(-1, 1, 2)
    homografia, mascara = cv2.findHomography(origem, destino, cv2.RANSAC, 4.0)
    if homografia is None or mascara is None or not np.isfinite(homografia).all():
        raise ValueError("Falha ao estimar homografia confiável")
    inliers = np.count_nonzero(mascara)
    if (inliers < minimo_correspondencias or inliers / len(bons) < 0.3
            or np.linalg.matrix_rank(homografia) < 3):
        raise ValueError("Homografia degenerada ou com suporte insuficiente de correspondências")
    return homografia, inliers
