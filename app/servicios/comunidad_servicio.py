from datetime import datetime
from app.configuracion.errores import (
    ConflictoError,
    NoEncontradoError,
    ReglaNegocioError,
)
from app.configuracion.registro import obtener_logger
from app.esquemas.comunidad import ResenaEntrada
from app.modelos.comunidad import Deseado, Resena
from app.repositorios.comunidad_repositorio import ComunidadRepositorio

logger = obtener_logger("comunidad")


class ComunidadServicio:
    def __init__(self, repositorio: ComunidadRepositorio) -> None:
        self.repositorio = repositorio

    def crear_resena(
        self, usuario_id: int, titulo_id: int, datos: ResenaEntrada
    ) -> Resena:
        self._validar_titulo(titulo_id)
        if not self.repositorio.tiene_en_biblioteca(usuario_id, titulo_id):
            raise ReglaNegocioError(
                "Debes poseer el titulo en tu biblioteca para resenarlo"
            )

        if self.repositorio.obtener_resena(usuario_id, titulo_id):
            raise ConflictoError("Ya has dejado una resena para este titulo")

        resena = Resena(
            usuario_id=usuario_id,
            titulo_id=titulo_id,
            valoracion=datos.valoracion,
            comentario=datos.comentario,
        )
        self.repositorio.guardar_resena(resena)
        logger.info(
            "Resena creada",
            extra={
                "evento": "resena_creada",
                "datos": {"usuario_id": usuario_id, "titulo_id": titulo_id},
            },
        )
        return resena

    def agregar_deseado(self, usuario_id: int, titulo_id: int) -> Deseado:
        self._validar_titulo(titulo_id)
        if self.repositorio.obtener_deseado(usuario_id, titulo_id):
            raise ConflictoError("El titulo ya esta en tu lista de deseados")

        deseado = Deseado(usuario_id=usuario_id, titulo_id=titulo_id)
        self.repositorio.guardar_deseado(deseado)
        return deseado

    def quitar_deseado(self, usuario_id: int, titulo_id: int) -> None:
        deseado = self.repositorio.obtener_deseado(usuario_id, titulo_id)
        if not deseado:
            raise NoEncontradoError("El titulo no esta en tu lista de deseados")

        self.repositorio.eliminar_deseado(deseado)

    def listar_deseados(self, usuario_id: int) -> list[Deseado]:
        return self.repositorio.listar_deseados(usuario_id)

    def obtener_panel_popularidad(self, desde: datetime, hasta: datetime) -> dict:
        if desde > hasta:
            raise ReglaNegocioError(
                "La fecha de inicio no puede ser mayor a la fecha de fin"
            )

        return {
            "mas_deseados": self.repositorio.obtener_mas_deseados(desde, hasta),
            "mas_comprados": self.repositorio.obtener_mas_comprados(desde, hasta),
        }

    def _validar_titulo(self, titulo_id: int) -> None:
        if self.repositorio.obtener_titulo_activo(titulo_id) is None:
            raise NoEncontradoError(f"No existe el titulo con id {titulo_id}")
