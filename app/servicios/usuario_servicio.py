"""Gestion administrativa de usuarios"""

from app.configuracion.errores import (
    ConflictoError,
    NoEncontradoError,
    ReglaNegocioError,
)
from app.configuracion.registro import obtener_logger
from app.modelos.usuario import Usuario
from app.repositorios.usuario_repositorio import UsuarioRepositorio

logger = obtener_logger("admin")


class UsuarioServicio:
    def __init__(self, usuarios: UsuarioRepositorio) -> None:
        self.usuarios = usuarios

    def listar(
        self, busqueda: str | None, baneado: bool | None, pagina: int, limite: int
    ) -> tuple[list[Usuario], int]:
        return self.usuarios.listar(busqueda, baneado, pagina, limite)

    def obtener(self, usuario_id: int) -> Usuario:
        usuario = self.usuarios.obtener_por_id(usuario_id)
        if usuario is None:
            raise NoEncontradoError(f"No existe el usuario con id {usuario_id}")
        return usuario

    def cambiar_baneo(self, usuario_id: int, baneado: bool, admin: Usuario) -> Usuario:
        usuario = self.obtener(usuario_id)
        if usuario.id == admin.id:
            raise ReglaNegocioError("No puedes suspender tu propia cuenta")
        if usuario.rol == "admin":
            raise ReglaNegocioError("No se puede suspender a otro administrador")
        if usuario.baneado == baneado:
            estado = "suspendida" if baneado else "activa"
            raise ConflictoError(f"La cuenta ya esta {estado}")

        usuario.baneado = baneado
        self.usuarios.guardar(usuario)
        logger.warning(
            "Cuenta suspendida" if baneado else "Cuenta reactivada",
            extra={
                "evento": "baneo" if baneado else "desbaneo",
                "datos": {"usuario_id": usuario.id, "admin_id": admin.id},
            },
        )
        return usuario
