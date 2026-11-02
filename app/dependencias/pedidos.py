from typing import Annotated

from fastapi import Depends, Header

from app.dependencias.auth import SesionDep
from app.repositorios.catalogo_repositorio import TituloRepositorio
from app.repositorios.pedido_repositorio import CarritoRepositorio, PedidoRepositorio
from app.servicios.pedido_servicio import CarritoServicio, PedidoServicio


def obtener_carrito_servicio(sesion: SesionDep) -> CarritoServicio:
    return CarritoServicio(
        CarritoRepositorio(sesion), TituloRepositorio(sesion), PedidoRepositorio(sesion)
    )


def obtener_pedido_servicio(sesion: SesionDep) -> PedidoServicio:
    return PedidoServicio(PedidoRepositorio(sesion), CarritoRepositorio(sesion))


CarritoServicioDep = Annotated[CarritoServicio, Depends(obtener_carrito_servicio)]
PedidoServicioDep = Annotated[PedidoServicio, Depends(obtener_pedido_servicio)]

# Identificador del carrito de invitado: lo genera el cliente (por ejemplo un UUID) y lo envia en cada peticion
IdInvitadoDep = Annotated[
    str | None, Header(alias="X-Id-Invitado", min_length=8, max_length=64)
]
