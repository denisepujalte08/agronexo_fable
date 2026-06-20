from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth.dependencies import usuario_actual
from app.auth.models import Usuario
from app.lotes.models import Analisis, Vuelo
from app.lotes.router import lote_del_usuario
from app.ingesta.storage import url_descarga

router = APIRouter(prefix="/api/reportes", tags=["reportes"])


@router.get("/analisis/{analisis_id}/geojson")
def descargar_geojson(
    analisis_id: int,
    usuario: Usuario = Depends(usuario_actual),
    db: Session = Depends(get_db),
):
    """Devuelve URL firmada de descarga del GeoJSON de zonas (RFSA-01)."""
    analisis = db.get(Analisis, analisis_id)
    if analisis is None or analisis.estado != "listo":
        raise HTTPException(status_code=404, detail="Análisis no disponible")
    vuelo = db.get(Vuelo, analisis.vuelo_id)
    lote_del_usuario(vuelo.lote_id, usuario, db)
    if not analisis.resultado_geojson:
        raise HTTPException(status_code=404, detail="El análisis no tiene resultado exportado")
    return {"url": url_descarga(analisis.resultado_geojson)}
