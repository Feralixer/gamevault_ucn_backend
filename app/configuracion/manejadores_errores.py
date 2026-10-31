"""Manejador de excepciones centralizado: todas las respuestas de error tienen el mismo formato."""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from slowapi.errors import RateLimitExceeded
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.configuracion.errores import (
    AccesoDenegadoError,
    ErrorAplicacion,
    NoAutenticadoError,
)
from app.configuracion.registro import obtener_logger

logger = obtener_logger("errores")


def respuesta_error(
    codigo_http: int, tipo: str, mensaje: str, detalles: list | None = None
) -> JSONResponse:
    """Formato unico de error: {"error": {"tipo", "mensaje", "detalles"}}"""
    cuerpo = {"error": {"tipo": tipo, "mensaje": mensaje}}
    if detalles:
        cuerpo["error"]["detalles"] = detalles
    return JSONResponse(status_code=codigo_http, content=cuerpo)


def registrar_manejadores_errores(app: FastAPI) -> None:
    @app.exception_handler(ErrorAplicacion)
    async def manejar_error_aplicacion(
        peticion: Request, error: ErrorAplicacion
    ) -> JSONResponse:
        if isinstance(error, NoAutenticadoError | AccesoDenegadoError):
            logger.warning(
                "Acceso denegado",
                extra={
                    "evento": "acceso_denegado",
                    "datos": {
                        "ruta": peticion.url.path,
                        "metodo": peticion.method,
                        "motivo": error.mensaje,
                    },
                },
            )
        return respuesta_error(error.codigo_http, error.tipo, error.mensaje)

    @app.exception_handler(RateLimitExceeded)
    async def manejar_limite(
        peticion: Request, error: RateLimitExceeded
    ) -> JSONResponse:
        logger.warning(
            "Limite de peticiones excedido",
            extra={
                "evento": "limite_excedido",
                "datos": {
                    "ruta": peticion.url.path,
                    "ip": peticion.client.host if peticion.client else None,
                },
            },
        )
        return respuesta_error(
            429,
            "demasiadas_solicitudes",
            f"Demasiadas solicitudes, limite: {error.detail}",
        )

    @app.exception_handler(RequestValidationError)
    async def manejar_validacion(
        peticion: Request, error: RequestValidationError
    ) -> JSONResponse:
        detalles = [
            {
                "campo": ".".join(str(parte) for parte in e["loc"][1:]),
                "mensaje": e["msg"],
            }
            for e in error.errors()
        ]
        return respuesta_error(
            422, "datos_invalidos", "Los datos enviados no son validos", detalles
        )

    @app.exception_handler(StarletteHTTPException)
    async def manejar_http(
        peticion: Request, error: StarletteHTTPException
    ) -> JSONResponse:
        return respuesta_error(error.status_code, "error_http", str(error.detail))

    @app.exception_handler(Exception)
    async def manejar_error_inesperado(
        peticion: Request, error: Exception
    ) -> JSONResponse:
        logger.exception(
            "Error no controlado",
            extra={
                "evento": "error_interno",
                "datos": {"ruta": peticion.url.path, "metodo": peticion.method},
            },
        )
        return respuesta_error(
            500, "error_interno", "Ocurrio un error interno en el servidor"
        )
