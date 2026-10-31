from typing import Annotated

from fastapi import Depends

from app.dependencias.auth import SesionDep
from app.repositorios.usuario_repositorio import UsuarioRepositorio
from app.servicios.usuario_servicio import UsuarioServicio


def obtener_usuario_servicio(sesion: SesionDep) -> UsuarioServicio:
    return UsuarioServicio(UsuarioRepositorio(sesion))


UsuarioServicioDep = Annotated[UsuarioServicio, Depends(obtener_usuario_servicio)]
