from datetime import datetime
from fastapi import UploadFile

from app.configuracion.errores import (
    ConflictoError,
    NoEncontradoError,
    ReglaNegocioError,
)
from app.configuracion.registro import obtener_logger
from app.esquemas.catalogo import (
    ClasificacionEntrada,
    TituloFormulario,
    TituloRespuesta,
)
from app.modelos.base import a_utc, ahora
from app.modelos.catalogo import Clasificacion, Titulo
from app.repositorios.catalogo_repositorio import (
    ClasificacionRepositorio,
    TituloRepositorio,
)
from app.utilidades.archivos import eliminar_imagen, subir_imagen

logger = obtener_logger("catalogo")


def calcular_precio_vigente(
    titulo: Titulo, momento: datetime | None = None
) -> tuple[bool, int]:
    """Devuelve (en_oferta, precio_final) segun la vigencia de la oferta."""
    momento = momento or ahora()
    en_oferta = (
        titulo.precio_oferta is not None
        and titulo.oferta_inicio is not None
        and titulo.oferta_fin is not None
        and a_utc(titulo.oferta_inicio) <= momento <= a_utc(titulo.oferta_fin)
    )
    return en_oferta, titulo.precio_oferta if en_oferta else titulo.precio


def a_respuesta(titulo: Titulo) -> TituloRespuesta:
    en_oferta, precio_final = calcular_precio_vigente(titulo)
    return TituloRespuesta(
        id=titulo.id,
        nombre=titulo.nombre,
        descripcion=titulo.descripcion,
        precio=titulo.precio,
        precio_oferta=titulo.precio_oferta,
        oferta_inicio=titulo.oferta_inicio,
        oferta_fin=titulo.oferta_fin,
        en_oferta=en_oferta,
        precio_final=precio_final,
        clasificacion_id=titulo.clasificacion_id,
        imagen_url=titulo.imagen_url,
        activo=titulo.activo,
    )


class CatalogoServicio:
    def __init__(
        self, titulos: TituloRepositorio, clasificaciones: ClasificacionRepositorio
    ) -> None:
        self.titulos = titulos
        self.clasificaciones = clasificaciones

    # - Catalogo publico -

    def listar_publico(
        self,
        busqueda: str | None,
        clasificacion_id: int | None,
        precio_min: int | None,
        precio_max: int | None,
        solo_ofertas: bool,
        pagina: int,
        limite: int,
    ) -> tuple[list[TituloRespuesta], int]:
        titulos, total = self.titulos.listar_publico(
            busqueda,
            clasificacion_id,
            precio_min,
            precio_max,
            solo_ofertas,
            ahora(),
            pagina,
            limite,
        )
        return [a_respuesta(t) for t in titulos], total

    def obtener_publico(self, titulo_id: int) -> TituloRespuesta:
        titulo = self.titulos.obtener_por_id(titulo_id)
        if titulo is None or not titulo.activo:
            raise NoEncontradoError(f"No existe el titulo con id {titulo_id}")
        return a_respuesta(titulo)

    def listar_clasificaciones(
        self, incluir_inactivas: bool = False
    ) -> list[Clasificacion]:
        return self.clasificaciones.listar(incluir_inactivas)

    # - Backoffice: clasificaciones -

    def crear_clasificacion(self, datos: ClasificacionEntrada) -> Clasificacion:
        if self.clasificaciones.obtener_por_nombre(datos.nombre):
            raise ConflictoError("Ya existe una clasificacion con ese nombre")
        clasificacion = self.clasificaciones.guardar(
            Clasificacion(**datos.model_dump())
        )
        logger.info(
            "Clasificacion creada",
            extra={"evento": "clasificacion_creada", "datos": {"id": clasificacion.id}},
        )
        return clasificacion

    def actualizar_clasificacion(
        self, clasificacion_id: int, datos: ClasificacionEntrada
    ) -> Clasificacion:
        clasificacion = self._obtener_clasificacion(clasificacion_id)
        duplicada = self.clasificaciones.obtener_por_nombre(datos.nombre)
        if duplicada and duplicada.id != clasificacion_id:
            raise ConflictoError("Ya existe una clasificacion con ese nombre")
        clasificacion.nombre = datos.nombre
        clasificacion.descripcion = datos.descripcion
        return self.clasificaciones.guardar(clasificacion)

    def eliminar_clasificacion(self, clasificacion_id: int) -> None:
        """Eliminacion logica: solo si no tiene titulos activos."""
        clasificacion = self._obtener_clasificacion(clasificacion_id)
        if self.clasificaciones.contar_titulos_activos(clasificacion_id) > 0:
            raise ReglaNegocioError(
                "No se puede eliminar una clasificacion con titulos activos"
            )
        clasificacion.activo = False
        self.clasificaciones.guardar(clasificacion)
        logger.info(
            "Clasificacion eliminada",
            extra={
                "evento": "clasificacion_eliminada",
                "datos": {"id": clasificacion_id},
            },
        )

    # - Backoffice titulos -

    def listar_admin(
        self, incluir_inactivos: bool, pagina: int, limite: int
    ) -> tuple[list[TituloRespuesta], int]:
        titulos, total = self.titulos.listar_admin(incluir_inactivos, pagina, limite)
        return [a_respuesta(t) for t in titulos], total

    def crear_titulo(
        self, datos: TituloFormulario, imagen: UploadFile | None
    ) -> TituloRespuesta:
        self._obtener_clasificacion(datos.clasificacion_id)
        titulo = Titulo(**datos.model_dump())
        if imagen is not None:
            titulo.imagen_url, titulo.imagen_id_publico = subir_imagen(imagen)
        titulo = self.titulos.guardar(titulo)
        logger.info(
            "Titulo creado",
            extra={"evento": "titulo_creado", "datos": {"id": titulo.id}},
        )
        return a_respuesta(titulo)

    def actualizar_titulo(
        self, titulo_id: int, datos: TituloFormulario, imagen: UploadFile | None
    ) -> TituloRespuesta:
        titulo = self._obtener_titulo(titulo_id)
        self._obtener_clasificacion(datos.clasificacion_id)
        for campo, valor in datos.model_dump().items():
            setattr(titulo, campo, valor)
        if imagen is not None:
            id_anterior = titulo.imagen_id_publico
            titulo.imagen_url, titulo.imagen_id_publico = subir_imagen(imagen)
            if id_anterior:
                eliminar_imagen(id_anterior)
        return a_respuesta(self.titulos.guardar(titulo))

    def eliminar_imagen_titulo(self, titulo_id: int) -> TituloRespuesta:
        titulo = self._obtener_titulo(titulo_id)
        if not titulo.imagen_id_publico:
            raise NoEncontradoError("El titulo no tiene imagen")
        eliminar_imagen(titulo.imagen_id_publico)
        titulo.imagen_url = None
        titulo.imagen_id_publico = None
        return a_respuesta(self.titulos.guardar(titulo))

    def eliminar_titulo(self, titulo_id: int) -> None:
        """Eliminacion logica: el titulo deja de verse en el catalogo, pero se conserva para el historial."""
        titulo = self._obtener_titulo(titulo_id)
        titulo.activo = False
        self.titulos.guardar(titulo)
        logger.info(
            "Titulo eliminado",
            extra={"evento": "titulo_eliminado", "datos": {"id": titulo_id}},
        )

    def _obtener_titulo(self, titulo_id: int) -> Titulo:
        titulo = self.titulos.obtener_por_id(titulo_id)
        if titulo is None or not titulo.activo:
            raise NoEncontradoError(f"No existe el titulo con id {titulo_id}")
        return titulo

    def _obtener_clasificacion(self, clasificacion_id: int) -> Clasificacion:
        clasificacion = self.clasificaciones.obtener_por_id(clasificacion_id)
        if clasificacion is None or not clasificacion.activo:
            raise NoEncontradoError(
                f"No existe la clasificacion con id {clasificacion_id}"
            )
        return clasificacion
