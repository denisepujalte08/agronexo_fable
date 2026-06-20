from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.auth import models as auth_models  # noqa: F401 — registra tablas
from app.lotes import models as lotes_models  # noqa: F401
from app.auth.router import router as auth_router
from app.lotes.router import router as lotes_router
from app.ingesta.router import router as ingesta_router
from app.diagnostico.router import router as diagnostico_router
from app.reportes.router import router as reportes_router

app = FastAPI(
    title="AgroNexo API",
    description="Sistema de análisis geoespacial para agricultura de precisión",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def crear_tablas():
    # MVP: create_all. En producción migrar a Alembic.
    Base.metadata.create_all(bind=engine)


app.include_router(auth_router)
app.include_router(lotes_router)
app.include_router(ingesta_router)
app.include_router(diagnostico_router)
app.include_router(reportes_router)


@app.get("/api/health")
def health():
    return {"status": "ok"}
