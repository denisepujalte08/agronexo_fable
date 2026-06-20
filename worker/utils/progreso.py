"""Reporte de progreso a Redis para polling del frontend (RNF-04)."""
import redis
import config

_cliente = redis.from_url(config.REDIS_URL, decode_responses=True)


def reportar(analisis_id: int, porcentaje: int):
    _cliente.set(f"analisis:{analisis_id}:progreso", porcentaje, ex=3600)
