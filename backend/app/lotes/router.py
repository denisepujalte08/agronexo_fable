from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth.dependencies import usuario_actual
from app.auth.models import Usuario
from app.lotes import schemas
from app.lotes.models import Lote, Vuelo, Analisis

router = APIRouter(prefix="/api/lotes", tags=["lotes"])


def lote_del_usuario(lote_id: int, usuario: Usuario, db: Session) -> Lote:
    lote = db.get(Lote, lote_id)
    if lote is None or lote.usuario_id != usuario.id:
        raise HTTPException(status_code=404, detail="Lote no encontrado")
    return lote


@router.post("", response_model=schemas.LoteResponse, status_code=201)
def crear_lote(
    datos: schemas.LoteCreate,
    usuario: Usuario = Depends(usuario_actual),
    db: Session = Depends(get_db),
):
    lote = Lote(usuario_id=usuario.id, nombre=datos.nombre, cultivo=datos.cultivo)
    db.add(lote)
    db.commit()
    db.refresh(lote)
    return lote


@router.get("", response_model=list[schemas.LoteResponse])
def listar_lotes(
    usuario: Usuario = Depends(usuario_actual), db: Session = Depends(get_db)
):
    return db.query(Lote).filter(Lote.usuario_id == usuario.id).all()


@router.get("/{lote_id}", response_model=schemas.LoteResponse)
def obtener_lote(
    lote_id: int,
    usuario: Usuario = Depends(usuario_actual),
    db: Session = Depends(get_db),
):
    return lote_del_usuario(lote_id, usuario, db)


@router.post("/{lote_id}/vuelos", response_model=schemas.VueloResponse, status_code=201)
def crear_vuelo(
    lote_id: int,
    datos: schemas.VueloCreate,
    usuario: Usuario = Depends(usuario_actual),
    db: Session = Depends(get_db),
):
    lote_del_usuario(lote_id, usuario, db)
    vuelo = Vuelo(lote_id=lote_id, **datos.model_dump())
    db.add(vuelo)
    db.commit()
    db.refresh(vuelo)
    return vuelo


@router.get("/{lote_id}/vuelos", response_model=list[schemas.VueloResponse])
def listar_vuelos(
    lote_id: int,
    usuario: Usuario = Depends(usuario_actual),
    db: Session = Depends(get_db),
):
    lote_del_usuario(lote_id, usuario, db)
    return db.query(Vuelo).filter(Vuelo.lote_id == lote_id).all()


@router.get("/{lote_id}/historial", response_model=list[schemas.AnalisisResponse])
def historial(
    lote_id: int,
    usuario: Usuario = Depends(usuario_actual),
    db: Session = Depends(get_db),
):
    lote_del_usuario(lote_id, usuario, db)
    return (
        db.query(Analisis)
        .join(Vuelo, Analisis.vuelo_id == Vuelo.id)
        .filter(Vuelo.lote_id == lote_id)
        .order_by(Analisis.creado_en.desc())
        .all()
    )
