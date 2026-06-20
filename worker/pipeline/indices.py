"""Etapa 2 — Cálculo de índices de vegetación (RFMA-01)."""
import numpy as np


def _division_segura(num: np.ndarray, den: np.ndarray) -> np.ndarray:
    with np.errstate(divide="ignore", invalid="ignore"):
        resultado = num / den
    resultado[~np.isfinite(resultado)] = np.nan
    return resultado


def ndvi(bandas: dict) -> np.ndarray:
    nir, red = bandas["nir"], bandas["red"]
    return _division_segura(nir - red, nir + red)


def ndre(bandas: dict) -> np.ndarray:
    nir, rededge = bandas["nir"], bandas["rededge"]
    return _division_segura(nir - rededge, nir + rededge)


def savi(bandas: dict, L: float = 0.5) -> np.ndarray:
    nir, red = bandas["nir"], bandas["red"]
    return _division_segura((nir - red) * (1 + L), nir + red + L)


def exg(bandas: dict) -> np.ndarray:
    r, g, b = bandas["red"], bandas["green"], bandas["blue"]
    total = r + g + b
    rn = _division_segura(r, total)
    gn = _division_segura(g, total)
    bn = _division_segura(b, total)
    return 2 * gn - rn - bn


CALCULOS = {
    "ndvi": (ndvi, ["red", "nir"]),
    "ndre": (ndre, ["rededge", "nir"]),
    "savi": (savi, ["red", "nir"]),
    "exg": (exg, ["red", "green", "blue"]),
}


def calcular(nombre: str, bandas: dict) -> np.ndarray:
    funcion, _ = CALCULOS[nombre]
    return funcion(bandas)


def bandas_requeridas(nombre: str) -> list[str]:
    return CALCULOS[nombre][1]
