"""Integracion con Cloudinary para las imagenes del catalogo"""

import cloudinary
import cloudinary.uploader
from fastapi import UploadFile

from app.configuracion.config import obtener_configuracion
from app.configuracion.errores import ReglaNegocioError, SolicitudInvalidaError
from app.configuracion.registro import obtener_logger

configuracion = obtener_configuracion()
logger = obtener_logger("archivos")

TIPOS_PERMITIDOS = {"image/jpeg", "image/png", "image/webp"}
TAMANO_MAXIMO = 5 * 1024 * 1024  # 5 MB
CARPETA = "gamevault/titulos"


def _configurar() -> None:
    if not (
        configuracion.cloudinary_cloud_name
        and configuracion.cloudinary_api_key
        and configuracion.cloudinary_api_secret
    ):
        raise ReglaNegocioError(
            "Cloudinary no esta configurado, revisa las variables CLOUDINARY_* del .env"
        )
    cloudinary.config(
        cloud_name=configuracion.cloudinary_cloud_name,
        api_key=configuracion.cloudinary_api_key,
        api_secret=configuracion.cloudinary_api_secret,
        secure=True,
    )


def subir_imagen(archivo: UploadFile) -> tuple[str, str]:
    """Valida, sube y transforma la imagen. Devuelve (url, id_publico)."""
    if archivo.content_type not in TIPOS_PERMITIDOS:
        raise SolicitudInvalidaError("La imagen debe ser JPG, PNG o WEBP")
    contenido = archivo.file.read()
    if len(contenido) > TAMANO_MAXIMO:
        raise SolicitudInvalidaError("La imagen no puede superar los 5 MB")

    _configurar()
    resultado = cloudinary.uploader.upload(
        contenido,
        folder=CARPETA,
        transformation=[
            {"width": 800, "height": 800, "crop": "limit"},
            {"quality": "auto", "fetch_format": "auto"},
        ],
    )
    logger.info(
        "Imagen subida",
        extra={
            "evento": "imagen_subida",
            "datos": {"id_publico": resultado["public_id"]},
        },
    )
    return resultado["secure_url"], resultado["public_id"]


def eliminar_imagen(id_publico: str) -> None:
    _configurar()
    cloudinary.uploader.destroy(id_publico)
    logger.info(
        "Imagen eliminada",
        extra={"evento": "imagen_eliminada", "datos": {"id_publico": id_publico}},
    )
