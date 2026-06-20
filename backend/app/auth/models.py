from sqlalchemy import Column, Integer, String, DateTime, func
from app.database import Base


class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True)
    email = Column(String, unique=True, nullable=False, index=True)
    nombre = Column(String, nullable=False)
    password_hash = Column(String, nullable=False)
    creado_en = Column(DateTime, server_default=func.now())
