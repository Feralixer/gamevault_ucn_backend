from sqlmodel import Session, col, delete, func, select

from app.modelos.catalogo import Titulo
from app.modelos.comunidad import ItemBiblioteca
from app.modelos.pedido import Carrito, ItemCarrito, ItemPedido, Pedido


class CarritoRepositorio:
    def __init__(self, sesion: Session) -> None:
        self.sesion = sesion

    def obtener_por_usuario(self, usuario_id: int) -> Carrito | None:
        return self.sesion.exec(
            select(Carrito).where(Carrito.usuario_id == usuario_id)
        ).first()

    def obtener_por_invitado(self, id_invitado: str) -> Carrito | None:
        return self.sesion.exec(
            select(Carrito).where(Carrito.id_invitado == id_invitado)
        ).first()

    def crear(
        self, usuario_id: int | None = None, id_invitado: str | None = None
    ) -> Carrito:
        carrito = Carrito(usuario_id=usuario_id, id_invitado=id_invitado)
        self.sesion.add(carrito)
        self.sesion.commit()
        self.sesion.refresh(carrito)
        return carrito

    def listar_items(self, carrito_id: int) -> list[tuple[ItemCarrito, Titulo]]:
        """Items con el titulo actual de la BD (para validar precio y disponibilidad)"""
        consulta = (
            select(ItemCarrito, Titulo)
            .join(Titulo, col(Titulo.id) == ItemCarrito.titulo_id)
            .where(ItemCarrito.carrito_id == carrito_id)
            .order_by(ItemCarrito.id)
        )
        return list(self.sesion.exec(consulta).all())

    def obtener_item(self, carrito_id: int, titulo_id: int) -> ItemCarrito | None:
        consulta = select(ItemCarrito).where(
            ItemCarrito.carrito_id == carrito_id, ItemCarrito.titulo_id == titulo_id
        )
        return self.sesion.exec(consulta).first()

    def agregar_item(self, carrito_id: int, titulo_id: int) -> None:
        self.sesion.add(ItemCarrito(carrito_id=carrito_id, titulo_id=titulo_id))
        self.sesion.commit()

    def eliminar_item(self, item: ItemCarrito) -> None:
        self.sesion.delete(item)
        self.sesion.commit()

    def vaciar(self, carrito_id: int) -> None:
        self.sesion.exec(
            delete(ItemCarrito).where(ItemCarrito.carrito_id == carrito_id)
        )
        self.sesion.commit()

    def eliminar(self, carrito: Carrito) -> None:
        self.sesion.exec(
            delete(ItemCarrito).where(ItemCarrito.carrito_id == carrito.id)
        )
        self.sesion.delete(carrito)
        self.sesion.commit()


class PedidoRepositorio:
    def __init__(self, sesion: Session) -> None:
        self.sesion = sesion

    def obtener_por_clave(self, clave_idempotencia: str) -> Pedido | None:
        return self.sesion.exec(
            select(Pedido).where(Pedido.clave_idempotencia == clave_idempotencia)
        ).first()

    def obtener_por_codigo(self, codigo: str) -> Pedido | None:
        return self.sesion.exec(select(Pedido).where(Pedido.codigo == codigo)).first()

    def listar_por_usuario(
        self, usuario_id: int, pagina: int, limite: int
    ) -> tuple[list[Pedido], int]:
        filtro = Pedido.usuario_id == usuario_id
        total = self.sesion.exec(
            select(func.count()).select_from(Pedido).where(filtro)
        ).one()
        consulta = (
            select(Pedido)
            .where(filtro)
            .order_by(col(Pedido.fecha_creacion).desc())
            .offset((pagina - 1) * limite)
            .limit(limite)
        )
        return list(self.sesion.exec(consulta).all()), total

    def titulos_poseidos(self, usuario_id: int, titulo_ids: list[int]) -> set[int]:
        consulta = select(ItemBiblioteca.titulo_id).where(
            ItemBiblioteca.usuario_id == usuario_id,
            col(ItemBiblioteca.titulo_id).in_(titulo_ids),
        )
        return set(self.sesion.exec(consulta).all())

    def crear_compra(
        self, pedido: Pedido, items: list[ItemPedido], usuario_id: int, carrito_id: int
    ) -> Pedido:
        """Crea el pedido y su detalle, agrega a la biblioteca y vacia el carrito, si algo falla, se hace rollback y no queda nada a medias"""
        try:
            self.sesion.add(pedido)
            self.sesion.flush()  # obtiene pedido.id sin confirmar todavia
            for item in items:
                item.pedido_id = pedido.id
                self.sesion.add(item)
                self.sesion.add(
                    ItemBiblioteca(
                        usuario_id=usuario_id,
                        titulo_id=item.titulo_id,
                        pedido_id=pedido.id,
                    )
                )
            self.sesion.exec(
                delete(ItemCarrito).where(ItemCarrito.carrito_id == carrito_id)
            )
            self.sesion.commit()
        except Exception:
            self.sesion.rollback()
            raise
        self.sesion.refresh(pedido)
        return pedido

    def marcar_boleta_enviada(self, pedido: Pedido) -> None:
        pedido.boleta_enviada = True
        self.sesion.add(pedido)
        self.sesion.commit()
