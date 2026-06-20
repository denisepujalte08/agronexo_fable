"""Etapa 6 — Exportación de resultados (RFMP-05, RFSA-01)."""
import json
import tempfile
import geopandas as gpd
from minio import Minio
import config


def _cliente() -> Minio:
    return Minio(
        config.MINIO_ENDPOINT,
        access_key=config.MINIO_ACCESS_KEY,
        secret_key=config.MINIO_SECRET_KEY,
        secure=False,
    )


def exportar_geojson(gdf: gpd.GeoDataFrame, object_path: str) -> str:
    gdf_wgs84 = gdf.to_crs(4326)
    with tempfile.NamedTemporaryFile(suffix=".geojson", mode="w", delete=False) as tmp:
        tmp.write(gdf_wgs84.to_json())
        tmp_path = tmp.name
    _cliente().fput_object(config.MINIO_BUCKET, object_path, tmp_path)
    return object_path


def descargar_de_minio(object_path: str) -> str:
    tmp = tempfile.NamedTemporaryFile(suffix=".tif", delete=False)
    _cliente().fget_object(config.MINIO_BUCKET, object_path, tmp.name)
    return tmp.name
