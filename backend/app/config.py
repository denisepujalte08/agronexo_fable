from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql://agronexo:agronexo@localhost:5432/agronexo"
    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "redis://localhost:6379/1"
    minio_endpoint: str = "localhost:9000"
    minio_access_key: str = "agronexo"
    minio_secret_key: str = "agronexo123"
    minio_bucket: str = "agronexo"
    jwt_secret: str = "dev-secret"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 30

    class Config:
        env_file = ".env"


settings = Settings()
