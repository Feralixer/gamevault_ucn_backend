from datetime import datetime

from sqlmodel import Field, SQLModel

from app.modelos.base import ahora


class Usuario(SQLModel, table=True):
    __tablename__ = "usuarios"

    id: int | None = Field(default=None, primary_key=True)
    nombre: str = Field(max_length=100)
    correo: str = Field(max_length=120, unique=True, index=True)
    contrasena_hash: str = Field(max_length=100)
    rol: str = Field(default="usuario", max_length=20)  # "usuario" o "admin"
    verificado: bool = Field(default=False)
    baneado: bool = Field(default=False)
    fecha_creacion: datetime = Field(default_factory=ahora)


class CodigoVerificacion(SQLModel, table=True):
    __tablename__ = "codigos_verificacion"

    id: int | None = Field(default=None, primary_key=True)
    usuario_id: int = Field(foreign_key="usuarios.id", unique=True, ondelete="CASCADE")
    codigo_hash: str = Field(max_length=100)
    expira_en: datetime
    intentos: int = Field(default=0)
    bloqueado: bool = Field(default=False)


class TokenRevocado(SQLModel, table=True):
    """Blacklist: tokens JWT invalidados al cerrar sesion"""

    __tablename__ = "tokens_revocados"

    id: int | None = Field(default=None, primary_key=True)
    jti: str = Field(max_length=64, unique=True, index=True)
    expira_en: datetime = Field(index=True)
