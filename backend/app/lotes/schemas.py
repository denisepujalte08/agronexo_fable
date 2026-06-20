from datetime import datetime
from pydantic import BaseModel


class LoteCreate(BaseModel):
    nombre: str
    cultivo: str | None = None


class LoteResponse(BaseModel):
    id: int
    nombre: str
    cultivo: str | None
    creado_en: datetime

    class Config:
        from_attributes = True


class VueloCreate(BaseModel):
    fecha: datetime
    estadio_fenologico: str | None = None
    condiciones: str | None = None


class VueloResponse(BaseModel):
    id: int
    lote_id: int
    fecha: datetime
    estadio_fenologico: str | None
    archivo_original: str | None

    class Config:
        from_attributes = True


class AnalisisResponse(BaseModel):
    id: int
    vuelo_id: int
    indice: str
    estado: str
    area_total_ha: float | None
    area_afectada_ha: float | None
    creado_en: datetime

    class Config:
        from_attributes = True
