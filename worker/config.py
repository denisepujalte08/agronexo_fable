import os

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://agronexo:agronexo@localhost:5432/agronexo")
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/1")
MINIO_ENDPOINT = os.getenv("MINIO_ENDPOINT", "localhost:9000")
MINIO_ACCESS_KEY = os.getenv("MINIO_ACCESS_KEY", "agronexo")
MINIO_SECRET_KEY = os.getenv("MINIO_SECRET_KEY", "agronexo123")
MINIO_BUCKET = os.getenv("MINIO_BUCKET", "agronexo")
