from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator


class ClasificacionEntrada(BaseModel):
    nombre: str = Field(min_length=2, max_length=60, examples=["Accion"])
    descripcion: str | None = Field(default=None, max_length=300)


class ClasificacionRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    descripcion: str | None
    activo: bool


class TituloFormulario(BaseModel):
    """Datos de un titulo para crear o actualizar en la base de datos."""

    nombre: str = Field(min_length=2, max_length=150)
    descripcion: str | None = Field(default=None, max_length=1000)
    precio: int = Field(ge=0, description="Precio en pesos chilenos")
    precio_oferta: int | None = Field(default=None, ge=0)
    oferta_inicio: datetime | None = None
    oferta_fin: datetime | None = None
    clasificacion_id: int = Field(gt=0)

    @model_validator(mode="after")
    def validar_oferta(self) -> "TituloFormulario":
        campos_oferta = (self.precio_oferta, self.oferta_inicio, self.oferta_fin)
        if any(c is not None for c in campos_oferta) and not all(
            c is not None for c in campos_oferta
        ):
            raise ValueError(
                "Para una oferta se requieren precio_oferta, oferta_inicio y oferta_fin"
            )
        if self.precio_oferta is not None and self.precio_oferta >= self.precio:
            raise ValueError("El precio de oferta debe ser menor al precio normal")
        if (
            self.oferta_inicio
            and self.oferta_fin
            and self.oferta_inicio >= self.oferta_fin
        ):
            raise ValueError(
                "La fecha de inicio de la oferta debe ser anterior a la de fin"
            )
        return self


class TituloRespuesta(BaseModel):
    id: int
    nombre: str
    descripcion: str | None
    precio: int
    precio_oferta: int | None
    oferta_inicio: datetime | None
    oferta_fin: datetime | None
    en_oferta: bool
    precio_final: int
    clasificacion_id: int
    imagen_url: str | None
    activo: bool
