"""Etapa 4 — Vectorización: píxeles clasificados a polígonos (RFMP-02)."""
import numpy as np
import rasterio.features
from shapely.geometry import shape


def vectorizar(clasificado: np.ndarray, transform, clases: list[str]) -> list[dict]:
    """Convierte el raster clasificado en una lista de features.

    Cada feature: {"clase": str, "geometria": shapely geometry}
    """
    features = []
    mascara_valida = clasificado != 255
    for geom, valor in rasterio.features.shapes(
        clasificado, mask=mascara_valida, transform=transform
    ):
        valor = int(valor)
        if 0 <= valor < len(clases):
            features.append({"clase": clases[valor], "geometria": shape(geom)})
    return features
