from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class RegistroEntrada(BaseModel):
    nombre: str = Field(min_length=2, max_length=100, examples=["Benjamin Olmedo"])
    correo: EmailStr = Field(examples=["benjamin@ucn.cl"])
    contrasena: str = Field(min_length=8, max_length=64, examples=["senia1234"])

    @field_validator("correo")
    @classmethod
    def normalizar_correo(cls, valor: str) -> str:
        return valor.lower()

    @field_validator("contrasena")
    @classmethod
    def validar_fortaleza(cls, valor: str) -> str:
        if not any(c.isupper() for c in valor):
            raise ValueError("La contrasena debe tener al menos una mayuscula")
        if not any(c.islower() for c in valor):
            raise ValueError("La contrasena debe tener al menos una minuscula")
        if not any(c.isdigit() for c in valor):
            raise ValueError("La contrasena debe tener al menos un numero")
        if len(valor.encode("utf-8")) > 72:
            raise ValueError("La contrasena es demasiado larga")
        return valor


class VerificacionEntrada(BaseModel):
    correo: EmailStr
    codigo: str = Field(pattern=r"^\d{6}$", examples=["123456"])

    @field_validator("correo")
    @classmethod
    def normalizar_correo(cls, valor: str) -> str:
        return valor.lower()


class ReenvioCodigoEntrada(BaseModel):
    correo: EmailStr

    @field_validator("correo")
    @classmethod
    def normalizar_correo(cls, valor: str) -> str:
        return valor.lower()


class LoginEntrada(BaseModel):
    correo: EmailStr
    contrasena: str

    id_invitado: str | None = Field(
        default=None,
        max_length=64,
        description="Si se envia, el carrito de invitado se fusiona con el del usuario",
    )

    @field_validator("correo")
    @classmethod
    def normalizar_correo(cls, valor: str) -> str:
        return valor.lower()


class TokenRespuesta(BaseModel):
    token_acceso: str
    tipo_token: str = "bearer"
    expira_en_segundos: int


class UsuarioRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    correo: str
    rol: str
    verificado: bool
    baneado: bool
    fecha_creacion: datetime


class MensajeRespuesta(BaseModel):
    mensaje: str
