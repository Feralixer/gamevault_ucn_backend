from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class Pagina(BaseModel, Generic[T]):
    """Respuesta paginada reutilizable para cualquier listado."""

    elementos: list[T]
    total: int
    pagina: int
    limite: int
