"""Tarea principal del Worker GIS — orquesta el pipeline completo."""
import numpy as np
from celery import shared_task
from celery.utils.log import get_task_logger

from pipeline import lectura, indices, clasificacion, vectorizacion, simplificacion, exportacion
from utils import progreso, db

logger = get_task_logger(__name__)


@shared_task(name="procesar_ortomosaico", bind=True, max_retries=2)
def procesar_ortomosaico(self, analisis_id: int, object_path: str, indice: str):
    try:
        logger.info(f"Iniciando procesamiento de análisis {analisis_id} con índice {indice}")
        db.actualizar_estado(analisis_id, "procesando")
        progreso.reportar(analisis_id, 5)

        # Etapa 1 — Lectura
        logger.info(f"[{analisis_id}] Etapa 1: Descargando y leyendo bandas del archivo GeoTIFF...")
        local_path = exportacion.descargar_de_minio(object_path)
        nombres = indices.bandas_requeridas(indice)
        bandas, perfil = lectura.leer_bandas(local_path, nombres)
        progreso.reportar(analisis_id, 20)

        # Etapa 2 — Cálculo del índice
        logger.info(f"[{analisis_id}] Etapa 2: Calculando índice {indice}...")
        indice_array = indices.calcular(indice, bandas)
        progreso.reportar(analisis_id, 40)

        # Etapa 3 — Clasificación
        logger.info(f"[{analisis_id}] Etapa 3: Clasificando rangos del índice...")
        clasificado = clasificacion.clasificar(indice_array, indice)
        progreso.reportar(analisis_id, 55)

        # Etapa 4 — Vectorización
        logger.info(f"[{analisis_id}] Etapa 4: Vectorizando matriz clasificada (este paso puede tardar)...")
        features = vectorizacion.vectorizar(
            clasificado, perfil["transform"], clasificacion.CLASES
        )
        progreso.reportar(analisis_id, 70)

        # Etapa 5 — Simplificación + zonificación + severidad
        logger.info(f"[{analisis_id}] Etapa 5: Simplificando geometrías y calculando severidad...")
        gdf = simplificacion.procesar_vectores(features, perfil["crs"])
        promedios = {
            clase: float(np.nanmean(indice_array[clasificado == i]))
            for i, clase in enumerate(clasificacion.CLASES)
            if (clasificado == i).any()
        }
        gdf = simplificacion.calcular_severidad(gdf, promedios)
        progreso.reportar(analisis_id, 85)

        # Etapa 6 — Exportación
        logger.info(f"[{analisis_id}] Etapa 6: Exportando resultados a GeoJSON e insertando en la base de datos...")
        geojson_path = f"resultados/{analisis_id}/zonas.geojson"
        exportacion.exportar_geojson(gdf, geojson_path)
        db.guardar_zonas(analisis_id, gdf)

        area_total = float(gdf["area_ha"].sum())
        area_afectada = float(gdf[gdf["clase"].isin(["critico", "bajo"])]["area_ha"].sum())
        db.actualizar_estado(
            analisis_id,
            "listo",
            area_total_ha=area_total,
            area_afectada_ha=area_afectada,
            resultado_geojson=geojson_path,
        )
        progreso.reportar(analisis_id, 100)
        logger.info(f"[{analisis_id}] Procesamiento completado con éxito.")

    except Exception as exc:
        logger.error(f"[{analisis_id}] Error en el procesamiento del ortomosaico: {exc}", exc_info=True)
        db.actualizar_estado(analisis_id, "error")
        raise self.retry(exc=exc)  # RNF-15: reintentos automáticos

