from typing import Annotated
from datetime import datetime
from fastapi import APIRouter, Path, Query, status
from app.dependencias.auth import UsuarioActualDep, AdminDep
from app.dependencias.comunidad import ComunidadServicioDep
from app.esquemas.comunidad import ResenaEntrada, ResenaRespuesta, DeseadoRespuesta, PanelPopularidadRespuesta
from app.esquemas.usuario import MensajeRespuesta
from app.modelos.base import ahora, a_utc

router = APIRouter(tags=["Comunidad y Personalizacion"])

@router.post("/titulos/{titulo_id}/resenas", response_model=ResenaRespuesta, status_code=status.HTTP_201_CREATED)
def crear_resena(
    titulo_id: Annotated[int, Path(gt=0)],
    datos: ResenaEntrada,
    usuario: UsuarioActualDep,
    servicio: ComunidadServicioDep
):
    return servicio.crear_resena(usuario.id, titulo_id, datos)

@router.post("/titulos/{titulo_id}/deseados", response_model=DeseadoRespuesta, status_code=status.HTTP_201_CREATED)
def agregar_deseado(
    titulo_id: Annotated[int, Path(gt=0)],
    usuario: UsuarioActualDep,
    servicio: ComunidadServicioDep
):
    return servicio.agregar_deseado(usuario.id, titulo_id)

@router.delete("/titulos/{titulo_id}/deseados", response_model=MensajeRespuesta)
def quitar_deseado(
    titulo_id: Annotated[int, Path(gt=0)],
    usuario: UsuarioActualDep,
    servicio: ComunidadServicioDep
):
    servicio.quitar_deseado(usuario.id, titulo_id)
    return MensajeRespuesta(mensaje="Titulo quitado de la lista de deseados")

@router.get("/perfil/deseados", response_model=list[DeseadoRespuesta])
def listar_deseados(
    usuario: UsuarioActualDep,
    servicio: ComunidadServicioDep
):
    return servicio.listar_deseados(usuario.id)

@router.get("/admin/panel-popularidad", response_model=PanelPopularidadRespuesta)
def obtener_panel_popularidad(
    admin: AdminDep,
    servicio: ComunidadServicioDep,
    desde: Annotated[datetime, Query(description="Fecha inicio (UTC)")],
    hasta: Annotated[datetime | None, Query(description="Fecha fin (UTC)")] = None
):
    fecha_hasta = a_utc(hasta) if hasta else ahora()
    return servicio.obtener_panel_popularidad(a_utc(desde), fecha_hasta)