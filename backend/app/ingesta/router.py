import os
import tempfile
import uuid
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
import redis as redis_lib
from celery import Celery

from app.config import settings
from app.database import get_db
from app.auth.dependencies import usuario_actual
from app.auth.models import Usuario
from app.lotes.models import Lote, Vuelo, Analisis
from app.lotes.router import lote_del_usuario
from app.ingesta.validators import validar_geotiff
from app.ingesta.storage import cliente_minio, asegurar_bucket

router = APIRouter(prefix="/api/ingesta", tags=["ingesta"])

celery_client = Celery("agronexo", broker=settings.celery_broker_url)
redis_estado = redis_lib.from_url(settings.redis_url, decode_responses=True)

TAMANO_MAXIMO = 5 * 1024 * 1024 * 1024  # 5 GB (RNF-17)


@router.post("/lotes/{lote_id}/vuelos/{vuelo_id}/upload", status_code=201)
def subir_geotiff(
    lote_id: int,
    vuelo_id: int,
    archivo: UploadFile = File(...),
    usuario: Usuario = Depends(usuario_actual),
    db: Session = Depends(get_db),
):
    lote_del_usuario(lote_id, usuario, db)
    vuelo = db.get(Vuelo, vuelo_id)
    if vuelo is None or vuelo.lote_id != lote_id:
        raise HTTPException(status_code=404, detail="Vuelo no encontrado")

    if not archivo.filename.lower().endswith((".tif", ".tiff")):
        raise HTTPException(status_code=422, detail="Solo se aceptan archivos GeoTIFF (.tif)")

    # Guardar a archivo temporal para validar antes de subir a MinIO
    with tempfile.NamedTemporaryFile(suffix=".tif", delete=False) as tmp:
        tamano = 0
        while chunk := archivo.file.read(1024 * 1024):
            tamano += len(chunk)
            if tamano > TAMANO_MAXIMO:
                os.unlink(tmp.name)
                raise HTTPException(status_code=413, detail="El archivo supera el límite de 5 GB")
            tmp.write(chunk)
        tmp_path = tmp.name

    try:
        metadatos = validar_geotiff(tmp_path)  # RFME-02
    except ValueError as e:
        os.unlink(tmp_path)
        raise HTTPException(status_code=422, detail=str(e))

    # Subir a MinIO con estructura usuario/lote/vuelo/
    asegurar_bucket()
    object_path = f"{usuario.id}/{lote_id}/{vuelo_id}/{uuid.uuid4().hex}_{archivo.filename}"
    cliente_minio().fput_object(settings.minio_bucket, object_path, tmp_path)
    os.unlink(tmp_path)

    vuelo.archivo_original = object_path
    db.commit()

    return {"mensaje": "Archivo cargado y validado", "metadatos": metadatos}


@router.post("/vuelos/{vuelo_id}/analizar", status_code=202)
def solicitar_analisis(
    vuelo_id: int,
    indice: str = "ndvi",
    usuario: Usuario = Depends(usuario_actual),
    db: Session = Depends(get_db),
):
    vuelo = db.get(Vuelo, vuelo_id)
    if vuelo is None:
        raise HTTPException(status_code=404, detail="Vuelo no encontrado")
    lote_del_usuario(vuelo.lote_id, usuario, db)
    if not vuelo.archivo_original:
        raise HTTPException(status_code=422, detail="El vuelo no tiene archivo cargado")

    analisis = Analisis(vuelo_id=vuelo_id, indice=indice, estado="pendiente")
    db.add(analisis)
    db.commit()
    db.refresh(analisis)

    tarea = celery_client.send_task(
        "procesar_ortomosaico",
        args=[analisis.id, vuelo.archivo_original, indice],
    )
    analisis.tarea_id = tarea.id
    db.commit()

    return {"analisis_id": analisis.id, "estado": "pendiente"}


@router.get("/analisis/{analisis_id}/estado")
def estado_analisis(
    analisis_id: int,
    usuario: Usuario = Depends(usuario_actual),
    db: Session = Depends(get_db),
):
    analisis = db.get(Analisis, analisis_id)
    if analisis is None:
        raise HTTPException(status_code=404, detail="Análisis no encontrado")
    vuelo = db.get(Vuelo, analisis.vuelo_id)
    lote_del_usuario(vuelo.lote_id, usuario, db)

    progreso = redis_estado.get(f"analisis:{analisis_id}:progreso")
    return {
        "analisis_id": analisis_id,
        "estado": analisis.estado,
        "progreso": int(progreso) if progreso else 0,
    }
