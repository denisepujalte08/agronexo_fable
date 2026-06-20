from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
import config

engine = create_engine(config.DATABASE_URL)
Session = sessionmaker(bind=engine)


def actualizar_estado(analisis_id: int, estado: str, **campos):
    sets = ", ".join([f"{k} = :{k}" for k in campos] + ["estado = :estado"])
    with Session() as s:
        s.execute(
            text(f"UPDATE analisis SET {sets} WHERE id = :id"),
            {"id": analisis_id, "estado": estado, **campos},
        )
        s.commit()


def guardar_zonas(analisis_id: int, gdf):
    """Inserta las zonas clasificadas en PostGIS."""
    gdf_wgs84 = gdf.to_crs(4326)
    with Session() as s:
        for _, fila in gdf_wgs84.iterrows():
            s.execute(
                text(
                    "INSERT INTO zonas_clasificadas "
                    "(analisis_id, clase, geometria, area_ha, indice_promedio, severidad) "
                    "VALUES (:aid, :clase, ST_Multi(ST_GeomFromText(:wkt, 4326)), :area, :prom, :sev)"
                ),
                {
                    "aid": analisis_id,
                    "clase": fila["clase"],
                    "wkt": fila.geometry.wkt,
                    "area": float(fila["area_ha"]),
                    "prom": float(fila.get("indice_promedio") or 0),
                    "sev": float(fila.get("severidad") or 0),
                },
            )
        s.commit()
