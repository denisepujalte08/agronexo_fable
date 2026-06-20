from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, func
from geoalchemy2 import Geometry
from app.database import Base


class Lote(Base):
    __tablename__ = "lotes"

    id = Column(Integer, primary_key=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False, index=True)
    nombre = Column(String, nullable=False)
    cultivo = Column(String)
    limites = Column(Geometry("POLYGON", srid=4326), nullable=True)
    creado_en = Column(DateTime, server_default=func.now())


class Vuelo(Base):
    __tablename__ = "vuelos"

    id = Column(Integer, primary_key=True)
    lote_id = Column(Integer, ForeignKey("lotes.id"), nullable=False, index=True)
    fecha = Column(DateTime, nullable=False)
    estadio_fenologico = Column(String)
    condiciones = Column(String)
    archivo_original = Column(String)  # path en MinIO
    creado_en = Column(DateTime, server_default=func.now())


class Analisis(Base):
    __tablename__ = "analisis"

    id = Column(Integer, primary_key=True)
    vuelo_id = Column(Integer, ForeignKey("vuelos.id"), nullable=False, index=True)
    indice = Column(String, nullable=False)  # ndvi, ndre, savi, exg
    estado = Column(String, default="pendiente")  # pendiente / procesando / listo / error
    tarea_id = Column(String)  # celery task id
    area_total_ha = Column(Float)
    area_afectada_ha = Column(Float)
    resultado_geojson = Column(String)  # path en MinIO al GeoJSON resultante
    creado_en = Column(DateTime, server_default=func.now())


class ZonaClasificada(Base):
    __tablename__ = "zonas_clasificadas"

    id = Column(Integer, primary_key=True)
    analisis_id = Column(Integer, ForeignKey("analisis.id"), nullable=False, index=True)
    clase = Column(String, nullable=False)  # critico / bajo / normal / alto
    geometria = Column(Geometry("MULTIPOLYGON", srid=4326), nullable=False)
    area_ha = Column(Float)
    indice_promedio = Column(Float)
    severidad = Column(Float)
