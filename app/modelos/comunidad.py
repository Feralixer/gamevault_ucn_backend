from datetime import datetime

from sqlmodel import Field, SQLModel, UniqueConstraint

from app.modelos.base import ahora


class ItemBiblioteca(SQLModel, table=True):
    """Titulo adquirido por un usuario."""

    __tablename__ = "biblioteca"
    __table_args__ = (
        UniqueConstraint("usuario_id", "titulo_id", name="uq_biblioteca"),
    )

    id: int | None = Field(default=None, primary_key=True)
    usuario_id: int = Field(foreign_key="usuarios.id", index=True)
    titulo_id: int = Field(foreign_key="titulos.id")
    pedido_id: int = Field(foreign_key="pedidos.id")
    fecha_adquisicion: datetime = Field(default_factory=ahora)


class Resena(SQLModel, table=True):
    __tablename__ = "resenas"
    __table_args__ = (UniqueConstraint("usuario_id", "titulo_id", name="uq_resena"),)

    id: int | None = Field(default=None, primary_key=True)
    usuario_id: int = Field(foreign_key="usuarios.id", index=True)
    titulo_id: int = Field(foreign_key="titulos.id", index=True)
    valoracion: int = Field(ge=1, le=5)
    comentario: str = Field(max_length=1000)
    fecha_creacion: datetime = Field(default_factory=ahora)


class Deseado(SQLModel, table=True):
    __tablename__ = "deseados"
    __table_args__ = (UniqueConstraint("usuario_id", "titulo_id", name="uq_deseado"),)

    id: int | None = Field(default=None, primary_key=True)
    usuario_id: int = Field(foreign_key="usuarios.id", index=True)
    titulo_id: int = Field(foreign_key="titulos.id", index=True)
    fecha_creacion: datetime = Field(default_factory=ahora, index=True)
