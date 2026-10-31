from datetime import datetime

from sqlmodel import Field, Relationship, SQLModel, UniqueConstraint

from app.modelos.base import ahora


class Carrito(SQLModel, table=True):
    """Un carrito pertenece a un usuario o a un invitado (id_invitado)"""

    __tablename__ = "carritos"

    id: int | None = Field(default=None, primary_key=True)
    usuario_id: int | None = Field(default=None, foreign_key="usuarios.id", unique=True)
    id_invitado: str | None = Field(default=None, max_length=64, unique=True)
    fecha_actualizacion: datetime = Field(default_factory=ahora)


class ItemCarrito(SQLModel, table=True):
    __tablename__ = "items_carrito"
    __table_args__ = (
        UniqueConstraint("carrito_id", "titulo_id", name="uq_item_carrito"),
    )

    id: int | None = Field(default=None, primary_key=True)
    carrito_id: int = Field(foreign_key="carritos.id", index=True, ondelete="CASCADE")
    titulo_id: int = Field(foreign_key="titulos.id")


class Pedido(SQLModel, table=True):
    __tablename__ = "pedidos"

    id: int | None = Field(default=None, primary_key=True)
    codigo: str = Field(max_length=36, unique=True, index=True)
    usuario_id: int = Field(foreign_key="usuarios.id", index=True)
    total: int = Field(ge=0)
    clave_idempotencia: str = Field(max_length=64, unique=True)
    boleta_enviada: bool = Field(default=False)
    fecha_creacion: datetime = Field(default_factory=ahora, index=True)

    items: list["ItemPedido"] = Relationship(back_populates="pedido")


class ItemPedido(SQLModel, table=True):
    """Detalle congelado: guarda nombre y precio al momento de la compra"""

    __tablename__ = "items_pedido"

    id: int | None = Field(default=None, primary_key=True)
    pedido_id: int = Field(foreign_key="pedidos.id", index=True)
    titulo_id: int = Field(foreign_key="titulos.id")
    nombre_titulo: str = Field(max_length=150)
    precio_unitario: int = Field(ge=0)

    pedido: Pedido | None = Relationship(back_populates="items")
