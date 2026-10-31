"""Importa todos los modelos para que SQLModel y Alembic registren las tablas"""

from app.modelos.catalogo import Clasificacion, Titulo
from app.modelos.comunidad import Deseado, ItemBiblioteca, Resena
from app.modelos.pedido import Carrito, ItemCarrito, ItemPedido, Pedido
from app.modelos.usuario import CodigoVerificacion, TokenRevocado, Usuario

__all__ = [
    "Carrito",
    "Clasificacion",
    "CodigoVerificacion",
    "Deseado",
    "ItemBiblioteca",
    "ItemCarrito",
    "ItemPedido",
    "Pedido",
    "Resena",
    "Titulo",
    "TokenRevocado",
    "Usuario",
]
