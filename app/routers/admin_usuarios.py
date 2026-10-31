from typing import Annotated

from fastapi import APIRouter, Path, Query

from app.dependencias.auth import AdminDep
from app.dependencias.usuarios import UsuarioServicioDep
from app.esquemas.paginacion import Pagina
from app.esquemas.usuario import UsuarioRespuesta

router = APIRouter(prefix="/admin/usuarios", tags=["Admin - Usuarios"])


@router.get("", response_model=Pagina[UsuarioRespuesta])
def listar_usuarios(
    admin: AdminDep,
    servicio: UsuarioServicioDep,
    busqueda: Annotated[
        str | None, Query(max_length=100, description="Busca por nombre o correo")
    ] = None,
    baneado: Annotated[
        bool | None, Query(description="Filtra por estado de suspension")
    ] = None,
    pagina: Annotated[int, Query(ge=1)] = 1,
    limite: Annotated[int, Query(ge=1, le=100)] = 10,
):
    usuarios, total = servicio.listar(busqueda, baneado, pagina, limite)
    return Pagina[UsuarioRespuesta](
        elementos=[UsuarioRespuesta.model_validate(u) for u in usuarios],
        total=total,
        pagina=pagina,
        limite=limite,
    )


@router.get("/{usuario_id}", response_model=UsuarioRespuesta)
def obtener_usuario(
    usuario_id: Annotated[int, Path(gt=0)],
    admin: AdminDep,
    servicio: UsuarioServicioDep,
):
    return servicio.obtener(usuario_id)


@router.patch("/{usuario_id}/banear", response_model=UsuarioRespuesta)
def banear_usuario(
    usuario_id: Annotated[int, Path(gt=0)],
    admin: AdminDep,
    servicio: UsuarioServicioDep,
):
    return servicio.cambiar_baneo(usuario_id, True, admin)


@router.patch("/{usuario_id}/desbanear", response_model=UsuarioRespuesta)
def desbanear_usuario(
    usuario_id: Annotated[int, Path(gt=0)],
    admin: AdminDep,
    servicio: UsuarioServicioDep,
):
    return servicio.cambiar_baneo(usuario_id, False, admin)
