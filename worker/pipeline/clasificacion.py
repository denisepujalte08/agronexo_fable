"""Etapa 3 — Clasificación por umbrales (RFMA-02, RFMA-03, RFMA-04)."""
import numpy as np
from skimage.filters import threshold_otsu

# Umbrales por defecto para NDVI — calibrar con criterio agronómico
UMBRALES_DEFAULT = {
    "ndvi": [0.2, 0.4, 0.6],   # critico < 0.2 <= bajo < 0.4 <= normal < 0.6 <= alto
    "ndre": [0.1, 0.25, 0.4],
    "savi": [0.15, 0.3, 0.5],
    "exg":  [0.05, 0.15, 0.25],
}
CLASES = ["critico", "bajo", "normal", "alto"]


def clasificar(indice_array: np.ndarray, indice: str, umbrales: list[float] | None = None) -> np.ndarray:
    """Devuelve un array entero: 0=critico, 1=bajo, 2=normal, 3=alto, 255=nodata."""
    if umbrales is None:
        umbrales = UMBRALES_DEFAULT.get(indice, UMBRALES_DEFAULT["ndvi"])
    clasificado = np.full(indice_array.shape, 255, dtype="uint8")
    valido = ~np.isnan(indice_array)
    clasificado[valido] = np.digitize(indice_array[valido], umbrales)
    return clasificado


def umbral_otsu(indice_array: np.ndarray) -> float:
    """Calibración automática de un punto de corte único (RFMA-03)."""
    valores = indice_array[~np.isnan(indice_array)]
    return float(threshold_otsu(valores))
