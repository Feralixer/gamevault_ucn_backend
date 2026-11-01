from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict

class ResenaEntrada(BaseModel):
    valoracion: int = Field(ge=1, le=5, description="Valoracion del 1 al 5")
    comentario: str = Field(max_length=1000)

class ResenaRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    usuario_id: int
    titulo_id: int
    valoracion: int
    comentario: str
    fecha_creacion: datetime

class DeseadoRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    titulo_id: int
    fecha_creacion: datetime

class ItemPopularidad(BaseModel):
    titulo_id: int
    nombre: str
    cantidad: int

class PanelPopularidadRespuesta(BaseModel):
    mas_deseados: list[ItemPopularidad]
    mas_comprados: list[ItemPopularidad]