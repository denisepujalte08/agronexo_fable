from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth.dependencies import usuario_actual
from app.auth.models import Usuario
from app.lotes.models import Analisis, Vuelo, Lote, ZonaClasificada
from app.lotes.router import lote_del_usuario
from app.diagnostico.reglas import diagnosticar

router = APIRouter(prefix="/api/diagnostico", tags=["diagnóstico"])


@router.get("/analisis/{analisis_id}")
def diagnostico_de_analisis(
    analisis_id: int,
    usuario: Usuario = Depends(usuario_actual),
    db: Session = Depends(get_db),
):
    analisis = db.get(Analisis, analisis_id)
    if analisis is None:
        raise HTTPException(status_code=404, detail="Análisis no encontrado")
    vuelo = db.get(Vuelo, analisis.vuelo_id)
    lote = lote_del_usuario(vuelo.lote_id, usuario, db)

    if analisis.estado != "listo":
        raise HTTPException(status_code=409, detail=f"El análisis está en estado '{analisis.estado}'")

    zonas = (
        db.query(ZonaClasificada)
        .filter(ZonaClasificada.analisis_id == analisis_id)
        .all()
    )

    resultados = []
    for zona in zonas:
        diag = diagnosticar(
            analisis.indice, zona.clase, lote.cultivo, vuelo.estadio_fenologico
        )
        resultados.append(
            {
                "zona_id": zona.id,
                "clase": zona.clase,
                "area_ha": zona.area_ha,
                "indice_promedio": zona.indice_promedio,
                "severidad": zona.severidad,
                **diag,
            }
        )

    return {
        "analisis_id": analisis_id,
        "lote": lote.nombre,
        "vuelo_id": vuelo.id,  # RFDR-05 trazabilidad
        "indice": analisis.indice,
        "zonas": resultados,
        "eficiencia": {  # RFGL-05
            "area_total_ha": analisis.area_total_ha,
            "area_prescrita_ha": analisis.area_afectada_ha,
            "ahorro_pct": (
                round(100 * (1 - analisis.area_afectada_ha / analisis.area_total_ha), 1)
                if analisis.area_total_ha and analisis.area_afectada_ha
                else None
            ),
        },
    }
