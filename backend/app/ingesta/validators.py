import rasterio
from rasterio.errors import RasterioIOError

INDICES_POR_BANDAS = {
    # cantidad mínima de bandas requeridas por índice
    "exg": 3,    # RGB
    "vari": 3,   # RGB
    "ndvi": 4,   # RGB + NIR
    "savi": 4,   # RGB + NIR
    "ndre": 5,   # RGB + RedEdge + NIR
}


def validar_geotiff(path: str) -> dict:
    """Valida un GeoTIFF y devuelve sus metadatos.

    Lanza ValueError con un mensaje claro si el archivo no es procesable.
    """
    try:
        with rasterio.open(path) as src:
            if src.crs is None:
                raise ValueError(
                    "El archivo no tiene sistema de coordenadas (CRS) definido"
                )
            if src.count < 3:
                raise ValueError(
                    f"El archivo tiene {src.count} banda(s); se requieren al menos 3 (RGB)"
                )
            indices_posibles = [
                nombre
                for nombre, minimo in INDICES_POR_BANDAS.items()
                if src.count >= minimo
            ]
            return {
                "bandas": src.count,
                "crs": str(src.crs),
                "ancho": src.width,
                "alto": src.height,
                "resolucion": [abs(src.transform.a), abs(src.transform.e)],
                "bounds": list(src.bounds),
                "indices_posibles": indices_posibles,
            }
    except RasterioIOError:
        raise ValueError("El archivo no es un GeoTIFF válido o está corrupto")
