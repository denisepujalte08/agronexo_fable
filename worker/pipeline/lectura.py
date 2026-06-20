"""Etapa 1 — Lectura del GeoTIFF (RFME-01, RFMP-01)."""
import math
import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.transform import Affine

# Mapeo de bandas asumido: 1=R, 2=G, 3=B, 4=NIR, 5=RedEdge
# Ajustar según el sensor real (RNF-28).
BANDAS = {"red": 1, "green": 2, "blue": 3, "nir": 4, "rededge": 5}


def leer_bandas(path: str, nombres: list[str]) -> tuple[dict, dict]:
    """Lee las bandas pedidas y devuelve (arrays, perfil del raster).
    
    Si la imagen supera una resolución máxima (3000px), aplica un submuestreo (downsampling)
    para evitar problemas de memoria (OOM - SIGKILL) durante la vectorización.
    """
    with rasterio.open(path) as src:
        ancho = src.width
        alto = src.height
        
        # Límite seguro para prevenir OOM en entornos locales/Docker
        limite_max = 3000
        factor = 1.0
        if ancho > limite_max or alto > limite_max:
            factor = max(ancho, alto) / limite_max

        new_width = int(math.ceil(ancho / factor))
        new_height = int(math.ceil(alto / factor))

        perfil = src.profile.copy()
        
        if factor > 1.0:
            # Re-escalar la transformación afín para mantener la georreferenciación correcta
            scale_x = ancho / new_width
            scale_y = alto / new_height
            nueva_transform = src.transform * Affine.scale(scale_x, scale_y)
            
            perfil.update({
                "width": new_width,
                "height": new_height,
                "transform": nueva_transform
            })

        arrays = {}
        for nombre in nombres:
            numero = BANDAS[nombre]
            if numero > src.count:
                raise ValueError(
                    f"El archivo tiene {src.count} bandas; "
                    f"el índice solicitado requiere la banda '{nombre}' (#{numero})"
                )
            
            if factor > 1.0:
                # Leer con submuestreo usando interpolación bilineal
                banda = src.read(
                    numero,
                    out_shape=(new_height, new_width),
                    resampling=Resampling.bilinear
                ).astype("float32")
            else:
                banda = src.read(numero).astype("float32")

            if src.nodata is not None:
                banda[banda == src.nodata] = np.nan
            arrays[nombre] = banda
            
        return arrays, perfil

