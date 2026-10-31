from datetime import datetime

from sqlmodel import Field, SQLModel

from app.modelos.base import ahora


class Clasificacion(SQLModel, table=True):
    __tablename__ = "clasificaciones"

    id: int | None = Field(default=None, primary_key=True)
    nombre: str = Field(max_length=60, unique=True)
    descripcion: str | None = Field(default=None, max_length=300)
    activo: bool = Field(default=True)


class Titulo(SQLModel, table=True):
    __tablename__ = "titulos"

    id: int | None = Field(default=None, primary_key=True)
    nombre: str = Field(max_length=150, index=True)
    descripcion: str | None = Field(default=None, max_length=1000)
    precio: int = Field(ge=0)  # en pesos chilenos
    precio_oferta: int | None = Field(default=None, ge=0)
    oferta_inicio: datetime | None = None
    oferta_fin: datetime | None = None
    clasificacion_id: int = Field(foreign_key="clasificaciones.id", index=True)
    imagen_url: str | None = Field(default=None, max_length=500)
    imagen_id_publico: str | None = Field(
        default=None, max_length=200
    )  # id de Cloudinary
    activo: bool = Field(default=True)  # soft delete
    fecha_creacion: datetime = Field(default_factory=ahora)
