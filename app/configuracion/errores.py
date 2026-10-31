"""Errores de la aplicacion. Los servicios los lanzan y el manejador central los traduce a HTTP."""


class ErrorAplicacion(Exception):
    """Error base: todos los errores controlados heredan de esta clase."""

    codigo_http = 400
    tipo = "error_aplicacion"

    def __init__(self, mensaje: str) -> None:
        super().__init__(mensaje)
        self.mensaje = mensaje


class SolicitudInvalidaError(ErrorAplicacion):
    codigo_http = 400
    tipo = "solicitud_invalida"


class NoAutenticadoError(ErrorAplicacion):
    codigo_http = 401
    tipo = "no_autenticado"


class AccesoDenegadoError(ErrorAplicacion):
    codigo_http = 403
    tipo = "acceso_denegado"


class NoEncontradoError(ErrorAplicacion):
    codigo_http = 404
    tipo = "no_encontrado"


class ConflictoError(ErrorAplicacion):
    codigo_http = 409
    tipo = "conflicto"


class ReglaNegocioError(ErrorAplicacion):
    codigo_http = 422
    tipo = "regla_negocio"
