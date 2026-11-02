from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Path, Query, Response, status

from app.dependencias.auth import UsuarioActualDep, UsuarioOpcionalDep
from app.dependencias.pedidos import (
    CarritoServicioDep,
    IdInvitadoDep,
    PedidoServicioDep,
)
from app.esquemas.paginacion import Pagina
from app.esquemas.pedido import (
    AgregarItemEntrada,
    CarritoRespuesta,
    ConfirmarPedidoEntrada,
    PedidoResumenRespuesta,
    PedidoRespuesta,
)
from app.servicios.pedido_servicio import enviar_boleta_pedido

router = APIRouter()


# - Carrito (usuario con token o invitado con X-Id-Invitado) -


@router.get("/carrito", response_model=CarritoRespuesta, tags=["Carrito"])
def ver_carrito(
    usuario: UsuarioOpcionalDep,
    servicio: CarritoServicioDep,
    id_invitado: IdInvitadoDep = None,
):
    return servicio.ver(usuario, id_invitado)


@router.post(
    "/carrito/items",
    response_model=CarritoRespuesta,
    status_code=status.HTTP_201_CREATED,
    tags=["Carrito"],
)
def agregar_item(
    datos: AgregarItemEntrada,
    usuario: UsuarioOpcionalDep,
    servicio: CarritoServicioDep,
    id_invitado: IdInvitadoDep = None,
):
    return servicio.agregar(usuario, id_invitado, datos.titulo_id)


@router.delete(
    "/carrito/items/{titulo_id}", response_model=CarritoRespuesta, tags=["Carrito"]
)
def quitar_item(
    titulo_id: Annotated[int, Path(gt=0)],
    usuario: UsuarioOpcionalDep,
    servicio: CarritoServicioDep,
    id_invitado: IdInvitadoDep = None,
):
    return servicio.quitar(usuario, id_invitado, titulo_id)


@router.delete("/carrito", response_model=CarritoRespuesta, tags=["Carrito"])
def vaciar_carrito(
    usuario: UsuarioOpcionalDep,
    servicio: CarritoServicioDep,
    id_invitado: IdInvitadoDep = None,
):
    return servicio.vaciar(usuario, id_invitado)


# - Pedidos (requiere token) -


@router.post(
    "/pedidos/confirmar",
    response_model=PedidoRespuesta,
    status_code=status.HTTP_201_CREATED,
    tags=["Pedidos"],
)
def confirmar_pedido(
    datos: ConfirmarPedidoEntrada,
    usuario: UsuarioActualDep,
    servicio: PedidoServicioDep,
    tareas: BackgroundTasks,
    respuesta: Response,
):
    pedido, es_nuevo = servicio.confirmar(usuario, datos.clave_idempotencia)
    if es_nuevo:
        # Boleta PDF + correo en segundo plano: no bloquea la respuesta
        tareas.add_task(enviar_boleta_pedido, pedido.id)
    else:
        # Reintento con la misma clave: devuelve el pedido existente sin crear otro ni reenviar la boleta
        respuesta.status_code = status.HTTP_200_OK
    return pedido


@router.get("/pedidos", response_model=Pagina[PedidoResumenRespuesta], tags=["Pedidos"])
def historial(
    usuario: UsuarioActualDep,
    servicio: PedidoServicioDep,
    pagina: Annotated[int, Query(ge=1)] = 1,
    limite: Annotated[int, Query(ge=1, le=100)] = 10,
):
    pedidos, total = servicio.listar(usuario, pagina, limite)
    return Pagina[PedidoResumenRespuesta](
        elementos=[PedidoResumenRespuesta.model_validate(p) for p in pedidos],
        total=total,
        pagina=pagina,
        limite=limite,
    )


@router.get("/pedidos/{codigo}", response_model=PedidoRespuesta, tags=["Pedidos"])
def detalle_pedido(
    codigo: Annotated[str, Path(max_length=36)],
    usuario: UsuarioActualDep,
    servicio: PedidoServicioDep,
):
    return servicio.obtener(usuario, codigo)
