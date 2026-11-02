"""Carrito de Compras"""

import uuid

from sqlalchemy.exc import IntegrityError
from sqlmodel import Session

from app.base_datos.sesion import motor
from app.configuracion.errores import (
    ConflictoError,
    NoEncontradoError,
    ReglaNegocioError,
    SolicitudInvalidaError,
)
from app.configuracion.registro import obtener_logger
from app.esquemas.pedido import CarritoRespuesta, ItemCarritoRespuesta
from app.modelos.pedido import Carrito, ItemPedido, Pedido
from app.modelos.usuario import Usuario
from app.repositorios.catalogo_repositorio import TituloRepositorio
from app.repositorios.pedido_repositorio import CarritoRepositorio, PedidoRepositorio
from app.servicios.catalogo_servicio import calcular_precio_vigente
from app.utilidades.boleta import formatear_precio, generar_boleta_pdf
from app.utilidades.correo import enviar_correo

logger = obtener_logger("pedidos")


class CarritoServicio:
    def __init__(
        self,
        carritos: CarritoRepositorio,
        titulos: TituloRepositorio,
        pedidos: PedidoRepositorio,
    ) -> None:
        self.carritos = carritos
        self.titulos = titulos
        self.pedidos = pedidos

    def ver(self, usuario: Usuario | None, id_invitado: str | None) -> CarritoRespuesta:
        carrito = self._buscar(usuario, id_invitado)
        return self._a_respuesta(carrito, id_invitado if usuario is None else None)

    def agregar(
        self, usuario: Usuario | None, id_invitado: str | None, titulo_id: int
    ) -> CarritoRespuesta:
        titulo = self.titulos.obtener_por_id(titulo_id)
        if titulo is None or not titulo.activo:
            raise NoEncontradoError(f"No existe el titulo con id {titulo_id}")
        if usuario and self.pedidos.titulos_poseidos(usuario.id, [titulo_id]):
            raise ConflictoError("Ya tienes este titulo en tu biblioteca")

        carrito = self._obtener_o_crear(usuario, id_invitado)
        if self.carritos.obtener_item(carrito.id, titulo_id):
            raise ConflictoError("El titulo ya esta en el carrito")
        self.carritos.agregar_item(carrito.id, titulo_id)
        return self._a_respuesta(carrito, id_invitado if usuario is None else None)

    def quitar(
        self, usuario: Usuario | None, id_invitado: str | None, titulo_id: int
    ) -> CarritoRespuesta:
        carrito = self._buscar(usuario, id_invitado)
        item = self.carritos.obtener_item(carrito.id, titulo_id) if carrito else None
        if item is None:
            raise NoEncontradoError("El titulo no esta en el carrito")
        self.carritos.eliminar_item(item)
        return self._a_respuesta(carrito, id_invitado if usuario is None else None)

    def vaciar(
        self, usuario: Usuario | None, id_invitado: str | None
    ) -> CarritoRespuesta:
        carrito = self._buscar(usuario, id_invitado)
        if carrito:
            self.carritos.vaciar(carrito.id)
        return self._a_respuesta(carrito, id_invitado if usuario is None else None)

    def fusionar(self, id_invitado: str, usuario_id: int) -> None:
        """Pasa los items del carrito de invitado al carrito del usuario al iniciar sesion"""
        carrito_invitado = self.carritos.obtener_por_invitado(id_invitado)
        if carrito_invitado is None:
            return
        carrito_usuario = self.carritos.obtener_por_usuario(
            usuario_id
        ) or self.carritos.crear(usuario_id=usuario_id)
        items = self.carritos.listar_items(carrito_invitado.id)
        poseidos = self.pedidos.titulos_poseidos(usuario_id, [t.id for _, t in items])
        agregados = 0
        for _, titulo in items:
            ya_esta = self.carritos.obtener_item(carrito_usuario.id, titulo.id)
            if titulo.activo and titulo.id not in poseidos and not ya_esta:
                self.carritos.agregar_item(carrito_usuario.id, titulo.id)
                agregados += 1
        self.carritos.eliminar(carrito_invitado)
        logger.info(
            "Carrito fusionado",
            extra={
                "evento": "carrito_fusionado",
                "datos": {"usuario_id": usuario_id, "items_agregados": agregados},
            },
        )

    def _buscar(
        self, usuario: Usuario | None, id_invitado: str | None
    ) -> Carrito | None:
        if usuario:
            return self.carritos.obtener_por_usuario(usuario.id)
        if id_invitado:
            return self.carritos.obtener_por_invitado(id_invitado)
        raise SolicitudInvalidaError(
            "Inicia sesion o envia el header X-Id-Invitado para usar el carrito"
        )

    def _obtener_o_crear(
        self, usuario: Usuario | None, id_invitado: str | None
    ) -> Carrito:
        carrito = self._buscar(usuario, id_invitado)
        if carrito:
            return carrito
        if usuario:
            return self.carritos.crear(usuario_id=usuario.id)
        return self.carritos.crear(id_invitado=id_invitado)

    def _a_respuesta(
        self, carrito: Carrito | None, id_invitado: str | None
    ) -> CarritoRespuesta:
        """Arma el carrito con precios y disponibilidad consultados en la BD en este momento"""
        items = []
        for _, titulo in self.carritos.listar_items(carrito.id) if carrito else []:
            en_oferta, precio_final = calcular_precio_vigente(titulo)
            items.append(
                ItemCarritoRespuesta(
                    titulo_id=titulo.id,
                    nombre=titulo.nombre,
                    precio=titulo.precio,
                    precio_final=precio_final,
                    en_oferta=en_oferta,
                    disponible=titulo.activo,
                )
            )
        total = sum(i.precio_final for i in items if i.disponible)
        return CarritoRespuesta(id_invitado=id_invitado, items=items, total=total)


class PedidoServicio:
    def __init__(
        self, pedidos: PedidoRepositorio, carritos: CarritoRepositorio
    ) -> None:
        self.pedidos = pedidos
        self.carritos = carritos

    def confirmar(
        self, usuario: Usuario, clave_idempotencia: str
    ) -> tuple[Pedido, bool]:
        """Crea el pedido. Devuelve (pedido, es_nuevo)"""
        existente = self._pedido_existente(usuario, clave_idempotencia)
        if existente:
            return existente, False

        carrito = self.carritos.obtener_por_usuario(usuario.id)
        filas = self.carritos.listar_items(carrito.id) if carrito else []
        if not filas:
            raise ReglaNegocioError("El carrito esta vacio")

        no_disponibles = [titulo.nombre for _, titulo in filas if not titulo.activo]
        if no_disponibles:
            raise ReglaNegocioError(
                f"Estos titulos ya no estan disponibles: {', '.join(no_disponibles)}"
            )
        poseidos = self.pedidos.titulos_poseidos(
            usuario.id, [titulo.id for _, titulo in filas]
        )
        if poseidos:
            raise ConflictoError(
                "Algunos titulos del carrito ya estan en tu biblioteca, quitalos para continuar"
            )

        items = []
        for _, titulo in filas:
            _, precio_final = calcular_precio_vigente(titulo)
            items.append(
                ItemPedido(
                    titulo_id=titulo.id,
                    nombre_titulo=titulo.nombre,
                    precio_unitario=precio_final,
                )
            )
        pedido = Pedido(
            codigo=str(uuid.uuid4()),
            usuario_id=usuario.id,
            total=sum(i.precio_unitario for i in items),
            clave_idempotencia=clave_idempotencia,
        )

        try:
            pedido = self.pedidos.crear_compra(pedido, items, usuario.id, carrito.id)
        except IntegrityError:
            existente = self._pedido_existente(usuario, clave_idempotencia)
            if existente:
                return existente, False
            raise

        logger.info(
            "Pedido confirmado",
            extra={
                "evento": "pedido_confirmado",
                "datos": {
                    "codigo": pedido.codigo,
                    "usuario_id": usuario.id,
                    "total": pedido.total,
                },
            },
        )
        return pedido, True

    def listar(
        self, usuario: Usuario, pagina: int, limite: int
    ) -> tuple[list[Pedido], int]:
        return self.pedidos.listar_por_usuario(usuario.id, pagina, limite)

    def obtener(self, usuario: Usuario, codigo: str) -> Pedido:
        pedido = self.pedidos.obtener_por_codigo(codigo)
        if pedido is None or pedido.usuario_id != usuario.id:
            raise NoEncontradoError("No existe el pedido")
        return pedido

    def _pedido_existente(
        self, usuario: Usuario, clave_idempotencia: str
    ) -> Pedido | None:
        existente = self.pedidos.obtener_por_clave(clave_idempotencia)
        if existente and existente.usuario_id != usuario.id:
            raise ConflictoError("La clave de idempotencia ya fue utilizada")
        if existente:
            logger.info(
                "Confirmacion repetida",
                extra={
                    "evento": "pedido_repetido",
                    "datos": {"codigo": existente.codigo},
                },
            )
        return existente


def enviar_boleta_pedido(pedido_id: int) -> None:
    """Tarea en segundo plano: genera la boleta PDF y la envia por correo una sola vez"""
    with Session(motor) as sesion:
        pedido = sesion.get(Pedido, pedido_id)
        if pedido is None or pedido.boleta_enviada:
            return
        usuario = sesion.get(Usuario, pedido.usuario_id)
        pdf = generar_boleta_pdf(pedido, pedido.items, usuario.nombre)
        html = (
            f"<h2>Gracias por tu compra, {usuario.nombre}</h2>"
            f"<p>Codigo de compra: <b>{pedido.codigo}</b></p>"
            f"<p>Total: <b>{formatear_precio(pedido.total)}</b></p>"
            f"<p>Adjuntamos tu boleta en PDF.</p>"
        )
        enviado = enviar_correo(
            usuario.correo,
            "Confirmacion de compra - GameVault UCN",
            html,
            adjuntos=[{"nombre": f"boleta_{pedido.codigo}.pdf", "contenido": pdf}],
        )
        if enviado:
            PedidoRepositorio(sesion).marcar_boleta_enviada(pedido)
