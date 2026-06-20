"""Etapa 5 — Simplificación, filtrado y zonificación (RFMP-03, RFMP-04, RFDR-02, RFDR-03)."""
import geopandas as gpd
import pandas as pd


def procesar_vectores(
    features: list[dict],
    crs,
    tolerancia_simplificacion: float = 1.0,   # metros (Douglas-Peucker)
    area_minima_m2: float = 100.0,            # filtra ruido
) -> gpd.GeoDataFrame:
    # Limpiar el CRS: si tiene un código EPSG estándar (ej. 3857), usamos la definición limpia
    # de la base de datos para evitar fallos por definiciones personalizadas (geokeys) del GeoTIFF.
    if hasattr(crs, "to_epsg") and crs.to_epsg() is not None:
        crs_limpio = f"EPSG:{crs.to_epsg()}"
    else:
        crs_limpio = crs

    gdf = gpd.GeoDataFrame(
        {"clase": [f["clase"] for f in features]},
        geometry=[f["geometria"] for f in features],
        crs=crs_limpio,
    )


    # Reproyectar a CRS métrico para áreas y simplificación en metros
    gdf_m = gdf.to_crs(gdf.estimate_utm_crs())

    # RFMP-03: simplificación Douglas-Peucker
    gdf_m["geometry"] = gdf_m.geometry.simplify(tolerancia_simplificacion)

    # RFMP-04: filtrado de polígonos menores al área mínima
    gdf_m = gdf_m[gdf_m.geometry.area >= area_minima_m2].copy()

    # RFDR-02: zonificación — disolver áreas contiguas de la misma clase
    gdf_m = gdf_m.dissolve(by="clase", as_index=False)
    gdf_m["geometry"] = gdf_m.geometry.buffer(0)  # repara geometrías

    gdf_m["area_ha"] = gdf_m.geometry.area / 10_000
    return gdf_m


def calcular_severidad(gdf: gpd.GeoDataFrame, promedios: dict) -> gpd.GeoDataFrame:
    """RFDR-03: severidad = desvío del índice promedio de la zona vs el lote."""
    promedio_lote = pd.Series(promedios).mean()
    gdf["indice_promedio"] = gdf["clase"].map(promedios)
    gdf["severidad"] = ((promedio_lote - gdf["indice_promedio"]) / abs(promedio_lote)).round(3)
    return gdf
