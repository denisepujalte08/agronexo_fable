from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth import schemas, security
from app.auth.models import Usuario
from app.auth.dependencies import usuario_actual

router = APIRouter(prefix="/api/auth", tags=["autenticación"])


@router.post("/registro", response_model=schemas.UsuarioResponse, status_code=201)
def registro(datos: schemas.RegistroRequest, db: Session = Depends(get_db)):
    existe = db.query(Usuario).filter(Usuario.email == datos.email).first()
    if existe:
        raise HTTPException(status_code=409, detail="El email ya está registrado")
    usuario = Usuario(
        email=datos.email,
        nombre=datos.nombre,
        password_hash=security.hash_password(datos.password),
    )
    db.add(usuario)
    db.commit()
    db.refresh(usuario)
    return usuario


@router.post("/login", response_model=schemas.TokenResponse)
def login(datos: schemas.LoginRequest, db: Session = Depends(get_db)):
    usuario = db.query(Usuario).filter(Usuario.email == datos.email).first()
    if not usuario or not security.verificar_password(datos.password, usuario.password_hash):
        raise HTTPException(status_code=401, detail="Credenciales inválidas")
    return schemas.TokenResponse(access_token=security.crear_token(usuario.id))


@router.get("/me", response_model=schemas.UsuarioResponse)
def me(usuario: Usuario = Depends(usuario_actual)):
    return usuario
