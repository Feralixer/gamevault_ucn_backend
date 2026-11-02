from datetime import datetime

from sqlalchemy import and_, case
from sqlmodel import Session, col, func, select

from app.modelos.catalogo import Clasificacion, Titulo


class ClasificacionRepositorio:
    def __init__(self, sesion: Session) -> None:
        self.sesion = sesion

    def obtener_por_id(self, clasificacion_id: int) -> Clasificacion | None:
        return self.sesion.get(Clasificacion, clasificacion_id)

    def obtener_por_nombre(self, nombre: str) -> Clasificacion | None:
        consulta = select(Clasificacion).where(
            func.lower(Clasificacion.nombre) == nombre.lower()
        )
        return self.sesion.exec(consulta).first()

    def listar(self, incluir_inactivas: bool) -> list[Clasificacion]:
        consulta = select(Clasificacion).order_by(Clasificacion.nombre)
        if not incluir_inactivas:
            consulta = consulta.where(col(Clasificacion.activo).is_(True))
        return list(self.sesion.exec(consulta).all())

    def contar_titulos_activos(self, clasificacion_id: int) -> int:
        consulta = (
            select(func.count())
            .select_from(Titulo)
            .where(
                Titulo.clasificacion_id == clasificacion_id,
                col(Titulo.activo).is_(True),
            )
        )
        return self.sesion.exec(consulta).one()

    def guardar(self, clasificacion: Clasificacion) -> Clasificacion:
        self.sesion.add(clasificacion)
        self.sesion.commit()
        self.sesion.refresh(clasificacion)
        return clasificacion


class TituloRepositorio:
    def __init__(self, sesion: Session) -> None:
        self.sesion = sesion

    def obtener_por_id(self, titulo_id: int) -> Titulo | None:
        return self.sesion.get(Titulo, titulo_id)

    def listar_publico(
        self,
        busqueda: str | None,
        clasificacion_id: int | None,
        precio_min: int | None,
        precio_max: int | None,
        solo_ofertas: bool,
        momento: datetime,
        pagina: int,
        limite: int,
    ) -> tuple[list[Titulo], int]:
        """Titulos activos con filtros combinables. El precio se filtra por el precio vigente (precio_oferta si aun existe ,sino precio normal)"""
        en_oferta = and_(
            col(Titulo.precio_oferta).is_not(None),
            col(Titulo.oferta_inicio) <= momento,
            col(Titulo.oferta_fin) >= momento,
        )
        precio_final = case((en_oferta, Titulo.precio_oferta), else_=Titulo.precio)

        filtros = [col(Titulo.activo).is_(True)]
        if busqueda:
            filtros.append(col(Titulo.nombre).ilike(f"%{busqueda}%"))
        if clasificacion_id is not None:
            filtros.append(Titulo.clasificacion_id == clasificacion_id)
        if precio_min is not None:
            filtros.append(precio_final >= precio_min)
        if precio_max is not None:
            filtros.append(precio_final <= precio_max)
        if solo_ofertas:
            filtros.append(en_oferta)

        return self._paginar(filtros, pagina, limite)

    def listar_admin(
        self, incluir_inactivos: bool, pagina: int, limite: int
    ) -> tuple[list[Titulo], int]:
        filtros = [] if incluir_inactivos else [col(Titulo.activo).is_(True)]
        return self._paginar(filtros, pagina, limite)

    def guardar(self, titulo: Titulo) -> Titulo:
        self.sesion.add(titulo)
        self.sesion.commit()
        self.sesion.refresh(titulo)
        return titulo

    def _paginar(
        self, filtros: list, pagina: int, limite: int
    ) -> tuple[list[Titulo], int]:
        total = self.sesion.exec(
            select(func.count()).select_from(Titulo).where(*filtros)
        ).one()
        consulta = (
            select(Titulo)
            .where(*filtros)
            .order_by(Titulo.id)
            .offset((pagina - 1) * limite)
            .limit(limite)
        )
        return list(self.sesion.exec(consulta).all()), total
