from typing import Annotated
from fastapi import Depends
from app.dependencias.auth import SesionDep
from app.repositorios.comunidad_repositorio import ComunidadRepositorio
from app.servicios.comunidad_servicio import ComunidadServicio

def obtener_comunidad_servicio(sesion: SesionDep) -> ComunidadServicio:
    return ComunidadServicio(ComunidadRepositorio(sesion))

ComunidadServicioDep = Annotated[ComunidadServicio, Depends(obtener_comunidad_servicio)]