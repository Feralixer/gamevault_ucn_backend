from typing import Annotated

from fastapi import Depends

from app.dependencias.auth import SesionDep
from app.repositorios.catalogo_repositorio import (
    ClasificacionRepositorio,
    TituloRepositorio,
)
from app.servicios.catalogo_servicio import CatalogoServicio


def obtener_catalogo_servicio(sesion: SesionDep) -> CatalogoServicio:
    return CatalogoServicio(TituloRepositorio(sesion), ClasificacionRepositorio(sesion))


CatalogoServicioDep = Annotated[CatalogoServicio, Depends(obtener_catalogo_servicio)]
