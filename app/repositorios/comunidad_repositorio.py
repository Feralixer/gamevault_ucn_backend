from datetime import datetime
from sqlmodel import Session, select, func, desc
from app.modelos.comunidad import Resena, Deseado, ItemBiblioteca
from app.modelos.pedido import ItemPedido, Pedido
from app.modelos.catalogo import Titulo


class ComunidadRepositorio:
    def __init__(self, sesion: Session) -> None:
        self.sesion = sesion

    def obtener_titulo_activo(self, titulo_id: int) -> Titulo | None:
        titulo = self.sesion.get(Titulo, titulo_id)
        return titulo if titulo and titulo.activo else None

    def tiene_en_biblioteca(self, usuario_id: int, titulo_id: int) -> bool:
        consulta = select(ItemBiblioteca).where(
            ItemBiblioteca.usuario_id == usuario_id,
            ItemBiblioteca.titulo_id == titulo_id,
        )
        return self.sesion.exec(consulta).first() is not None

    def obtener_resena(self, usuario_id: int, titulo_id: int) -> Resena | None:
        consulta = select(Resena).where(
            Resena.usuario_id == usuario_id, Resena.titulo_id == titulo_id
        )
        return self.sesion.exec(consulta).first()

    def guardar_resena(self, resena: Resena) -> Resena:
        self.sesion.add(resena)
        self.sesion.commit()
        self.sesion.refresh(resena)
        return resena

    def obtener_deseado(self, usuario_id: int, titulo_id: int) -> Deseado | None:
        consulta = select(Deseado).where(
            Deseado.usuario_id == usuario_id, Deseado.titulo_id == titulo_id
        )
        return self.sesion.exec(consulta).first()

    def listar_deseados(self, usuario_id: int) -> list[Deseado]:
        consulta = (
            select(Deseado)
            .where(Deseado.usuario_id == usuario_id)
            .order_by(desc(Deseado.fecha_creacion))
        )
        return list(self.sesion.exec(consulta).all())

    def guardar_deseado(self, deseado: Deseado) -> Deseado:
        self.sesion.add(deseado)
        self.sesion.commit()
        self.sesion.refresh(deseado)
        return deseado

    def eliminar_deseado(self, deseado: Deseado) -> None:
        self.sesion.delete(deseado)
        self.sesion.commit()

    def obtener_mas_deseados(
        self, desde: datetime, hasta: datetime, limite: int = 10
    ) -> list[dict]:
        consulta = (
            select(
                Deseado.titulo_id,
                Titulo.nombre,
                func.count(Deseado.id).label("cantidad"),
            )
            .join(Titulo)
            .where(Deseado.fecha_creacion >= desde, Deseado.fecha_creacion <= hasta)
            .group_by(Deseado.titulo_id, Titulo.nombre)
            .order_by(desc("cantidad"))
            .limit(limite)
        )
        resultados = self.sesion.exec(consulta).all()
        return [
            {"titulo_id": r[0], "nombre": r[1], "cantidad": r[2]} for r in resultados
        ]

    def obtener_mas_comprados(
        self, desde: datetime, hasta: datetime, limite: int = 10
    ) -> list[dict]:
        consulta = (
            select(
                ItemPedido.titulo_id,
                ItemPedido.nombre_titulo.label("nombre"),
                func.count(ItemPedido.id).label("cantidad"),
            )
            .join(Pedido)
            .where(Pedido.fecha_creacion >= desde, Pedido.fecha_creacion <= hasta)
            .group_by(ItemPedido.titulo_id, ItemPedido.nombre_titulo)
            .order_by(desc("cantidad"))
            .limit(limite)
        )
        resultados = self.sesion.exec(consulta).all()
        return [
            {"titulo_id": r[0], "nombre": r[1], "cantidad": r[2]} for r in resultados
        ]
