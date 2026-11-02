from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class AgregarItemEntrada(BaseModel):
    titulo_id: int = Field(gt=0)


class ItemCarritoRespuesta(BaseModel):
    titulo_id: int
    nombre: str
    precio: int
    precio_final: int
    en_oferta: bool
    disponible: bool


class CarritoRespuesta(BaseModel):
    id_invitado: str | None
    items: list[ItemCarritoRespuesta]
    total: int


class ConfirmarPedidoEntrada(BaseModel):
    clave_idempotencia: str = Field(
        min_length=8, max_length=64, examples=["b1f7c2a0-3d4e-4f5a-9b8c-7d6e5f4a3b2c"]
    )


class ItemPedidoRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    titulo_id: int
    nombre_titulo: str
    precio_unitario: int


class PedidoRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    codigo: str
    total: int
    boleta_enviada: bool
    fecha_creacion: datetime
    items: list[ItemPedidoRespuesta]


class PedidoResumenRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    codigo: str
    total: int
    fecha_creacion: datetime
