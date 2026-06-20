from minio import Minio
from app.config import settings


def cliente_minio() -> Minio:
    return Minio(
        settings.minio_endpoint,
        access_key=settings.minio_access_key,
        secret_key=settings.minio_secret_key,
        secure=False,
    )


def asegurar_bucket():
    cliente = cliente_minio()
    if not cliente.bucket_exists(settings.minio_bucket):
        cliente.make_bucket(settings.minio_bucket)


def url_descarga(object_path: str, expira_segundos: int = 3600) -> str:
    from datetime import timedelta
    cliente = cliente_minio()
    return cliente.presigned_get_object(
        settings.minio_bucket, object_path, expires=timedelta(seconds=expira_segundos)
    )
