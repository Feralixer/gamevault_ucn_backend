from typing import Annotated

from fastapi import APIRouter, File, Form, Path, Query, Response, UploadFile, status

from app.dependencias.auth import AdminDep
from app.dependencias.catalogo import CatalogoServicioDep
from app.esquemas.catalogo import (
    ClasificacionEntrada,
    ClasificacionRespuesta,
    TituloFormulario,
    TituloRespuesta,
)
from app.esquemas.paginacion import Pagina

router = APIRouter()

PaginaQuery = Annotated[int, Query(ge=1)]
LimiteQuery = Annotated[int, Query(ge=1, le=100)]
IdTitulo = Annotated[int, Path(gt=0)]
IdClasificacion = Annotated[int, Path(gt=0)]


# - Catalogo publico (sin token) -


@router.get(
    "/catalogo/titulos", response_model=Pagina[TituloRespuesta], tags=["Catalogo"]
)
def listar_titulos(
    servicio: CatalogoServicioDep,
    busqueda: Annotated[
        str | None, Query(max_length=100, description="Busca por nombre")
    ] = None,
    clasificacion_id: Annotated[int | None, Query(gt=0)] = None,
    precio_min: Annotated[int | None, Query(ge=0)] = None,
    precio_max: Annotated[int | None, Query(ge=0)] = None,
    solo_ofertas: bool = False,
    pagina: PaginaQuery = 1,
    limite: LimiteQuery = 10,
):
    titulos, total = servicio.listar_publico(
        busqueda, clasificacion_id, precio_min, precio_max, solo_ofertas, pagina, limite
    )
    return Pagina[TituloRespuesta](
        elementos=titulos, total=total, pagina=pagina, limite=limite
    )


@router.get(
    "/catalogo/titulos/{titulo_id}", response_model=TituloRespuesta, tags=["Catalogo"]
)
def obtener_titulo(titulo_id: IdTitulo, servicio: CatalogoServicioDep):
    return servicio.obtener_publico(titulo_id)


@router.get(
    "/catalogo/clasificaciones",
    response_model=list[ClasificacionRespuesta],
    tags=["Catalogo"],
)
def listar_clasificaciones(servicio: CatalogoServicioDep):
    return servicio.listar_clasificaciones()


# - Backoffice: clasificaciones (solo admin) -


@router.get(
    "/admin/clasificaciones",
    response_model=list[ClasificacionRespuesta],
    tags=["Admin - Catalogo"],
)
def listar_clasificaciones_admin(
    admin: AdminDep, servicio: CatalogoServicioDep, incluir_inactivas: bool = False
):
    return servicio.listar_clasificaciones(incluir_inactivas)


@router.post(
    "/admin/clasificaciones",
    response_model=ClasificacionRespuesta,
    status_code=status.HTTP_201_CREATED,
    tags=["Admin - Catalogo"],
)
def crear_clasificacion(
    datos: ClasificacionEntrada, admin: AdminDep, servicio: CatalogoServicioDep
):
    return servicio.crear_clasificacion(datos)


@router.put(
    "/admin/clasificaciones/{clasificacion_id}",
    response_model=ClasificacionRespuesta,
    tags=["Admin - Catalogo"],
)
def actualizar_clasificacion(
    clasificacion_id: IdClasificacion,
    datos: ClasificacionEntrada,
    admin: AdminDep,
    servicio: CatalogoServicioDep,
):
    return servicio.actualizar_clasificacion(clasificacion_id, datos)


@router.delete(
    "/admin/clasificaciones/{clasificacion_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Admin - Catalogo"],
)
def eliminar_clasificacion(
    clasificacion_id: IdClasificacion, admin: AdminDep, servicio: CatalogoServicioDep
):
    servicio.eliminar_clasificacion(clasificacion_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# - Backoffice: titulos (solo admin) -


@router.get(
    "/admin/titulos", response_model=Pagina[TituloRespuesta], tags=["Admin - Catalogo"]
)
def listar_titulos_admin(
    admin: AdminDep,
    servicio: CatalogoServicioDep,
    incluir_inactivos: bool = False,
    pagina: PaginaQuery = 1,
    limite: LimiteQuery = 10,
):
    titulos, total = servicio.listar_admin(incluir_inactivos, pagina, limite)
    return Pagina[TituloRespuesta](
        elementos=titulos, total=total, pagina=pagina, limite=limite
    )


@router.post(
    "/admin/titulos",
    response_model=TituloRespuesta,
    status_code=status.HTTP_201_CREATED,
    tags=["Admin - Catalogo"],
)
def crear_titulo(
    datos: Annotated[TituloFormulario, Form()],
    admin: AdminDep,
    servicio: CatalogoServicioDep,
    imagen: Annotated[
        UploadFile | None, File(description="JPG, PNG o WEBP, maximo 5 MB")
    ] = None,
):
    return servicio.crear_titulo(datos, imagen)


@router.put(
    "/admin/titulos/{titulo_id}",
    response_model=TituloRespuesta,
    tags=["Admin - Catalogo"],
)
def actualizar_titulo(
    titulo_id: IdTitulo,
    datos: Annotated[TituloFormulario, Form()],
    admin: AdminDep,
    servicio: CatalogoServicioDep,
    imagen: Annotated[
        UploadFile | None, File(description="Opcional: reemplaza la imagen actual")
    ] = None,
):
    return servicio.actualizar_titulo(titulo_id, datos, imagen)


@router.delete(
    "/admin/titulos/{titulo_id}/imagen",
    response_model=TituloRespuesta,
    tags=["Admin - Catalogo"],
)
def eliminar_imagen_titulo(
    titulo_id: IdTitulo, admin: AdminDep, servicio: CatalogoServicioDep
):
    return servicio.eliminar_imagen_titulo(titulo_id)


@router.delete(
    "/admin/titulos/{titulo_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Admin - Catalogo"],
)
def eliminar_titulo(
    titulo_id: IdTitulo, admin: AdminDep, servicio: CatalogoServicioDep
):
    servicio.eliminar_titulo(titulo_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
