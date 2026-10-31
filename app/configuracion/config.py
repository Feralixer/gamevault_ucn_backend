"""Configuracion centralizada leida desde variables de entorno (.env)."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Configuracion(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    # Aplicacion
    nombre_app: str = "GameVault UCN"
    url_base_datos: str = "sqlite:///./gamevault.db"

    # JWT
    jwt_clave_secreta: str
    jwt_algoritmo: str = "HS256"
    jwt_minutos_expiracion: int = 60

    # Verificacion por correo
    codigo_minutos_expiracion: int = 15
    codigo_max_intentos: int = 5
    horas_eliminar_no_verificados: int = 24

    # Seguridad y limites en peticiones
    limite_peticiones_auth: str = "5/minute"
    minutos_intervalo_tareas: int = 60

    # Resend
    resend_api_key: str = ""
    correo_remitente: str = "onboarding@resend.dev"

    # Cloudinary
    cloudinary_cloud_name: str = ""
    cloudinary_api_key: str = ""
    cloudinary_api_secret: str = ""


@lru_cache
def obtener_configuracion() -> Configuracion:
    return Configuracion()
