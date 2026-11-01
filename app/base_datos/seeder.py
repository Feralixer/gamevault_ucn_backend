import uuid
from sqlmodel import Session, select, func
from app.base_datos.sesion import motor
from app.modelos.usuario import Usuario
from app.modelos.catalogo import Clasificacion, Titulo
from app.modelos.pedido import Pedido, ItemPedido
from app.modelos.comunidad import ItemBiblioteca, Deseado
from app.utilidades.seguridad import hashear_contrasena
from app.configuracion.registro import obtener_logger

logger = obtener_logger("seeder")


def poblar_base_datos() -> None:
    with Session(motor) as sesion:
        # verifica si ya existe algún usuario en la base de datos
        cantidad_usuarios = sesion.exec(select(func.count()).select_from(Usuario)).one()
        if cantidad_usuarios > 0:
            return

        logger.info("Iniciando carga de datos semilla en la base de datos")

        # crear usuarios
        admin = Usuario(
            nombre="Super Admin",
            correo="admin@ucn.cl",
            contrasena_hash=hashear_contrasena("admin123"),
            rol="admin",
            verificado=True,
        )
        usuario_prueba1 = Usuario(
            nombre="Usuario Jugador 1",
            correo="jugador1@ucn.cl",
            contrasena_hash=hashear_contrasena("jugador123"),
            rol="usuario",
            verificado=True,
        )
        usuario_prueba2 = Usuario(
            nombre="Usuario Jugador 2",
            correo="jugador2@ucn.cl",
            contrasena_hash=hashear_contrasena("jugador123"),
            rol="usuario",
            verificado=True,
        )
        sesion.add_all([admin, usuario_prueba1, usuario_prueba2])
        sesion.commit()
        sesion.refresh(admin)
        sesion.refresh(usuario_prueba1)
        sesion.refresh(usuario_prueba2)

        # crear clasificaciones y titulos
        clasificacion_rpg = Clasificacion(
            nombre="RPG", descripcion="Juegos de rol", activo=True
        )
        clasificacion_accion = Clasificacion(
            nombre="Accion", descripcion="Juegos de accion", activo=True
        )
        sesion.add_all([clasificacion_rpg, clasificacion_accion])
        sesion.commit()
        sesion.refresh(clasificacion_rpg)
        sesion.refresh(clasificacion_accion)

        # crear un titulo de ejemplo
        titulo1 = Titulo(
            nombre="Elden Vault",
            descripcion="Juego del ano",
            precio=45000,
            clasificacion_id=clasificacion_rpg.id,
            activo=True,
        )
        titulo2 = Titulo(
            nombre="Cyber Attack",
            descripcion="Shooter futurista",
            precio=25000,
            clasificacion_id=clasificacion_accion.id,
            activo=True,
        )
        titulo3 = Titulo(
            nombre="Farm Simulator UCN",
            descripcion="Simulador de granja",
            precio=15000,
            clasificacion_id=clasificacion_rpg.id,
            activo=True,
        )
        sesion.add_all([titulo1, titulo2, titulo3])
        sesion.commit()
        sesion.refresh(titulo1)
        sesion.refresh(titulo2)
        sesion.refresh(titulo3)

        # crear pedido e ItemBiblioteca para que el usuario pueda probar resenas
        pedido_1 = Pedido(
            codigo=str(uuid.uuid4()),
            usuario_id=usuario_prueba1.id,
            total=titulo1.precio + titulo2.precio,
            clave_idempotencia=str(uuid.uuid4()),
            boleta_enviada=True,
        )
        sesion.add(pedido_1)
        sesion.commit()
        sesion.refresh(pedido_1)

        sesion.add_all(
            [
                ItemPedido(
                    pedido_id=pedido_1.id,
                    titulo_id=titulo1.id,
                    nombre_titulo=titulo1.nombre,
                    precio_unitario=titulo1.precio,
                ),
                ItemPedido(
                    pedido_id=pedido_1.id,
                    titulo_id=titulo2.id,
                    nombre_titulo=titulo2.nombre,
                    precio_unitario=titulo2.precio,
                ),
                ItemBiblioteca(
                    usuario_id=usuario_prueba1.id,
                    titulo_id=titulo1.id,
                    pedido_id=pedido_1.id,
                ),
                ItemBiblioteca(
                    usuario_id=usuario_prueba1.id,
                    titulo_id=titulo2.id,
                    pedido_id=pedido_1.id,
                ),
            ]
        )

        # pedido 2: jugador 2 compra Elden Vault
        pedido_2 = Pedido(
            codigo=str(uuid.uuid4()),
            usuario_id=usuario_prueba2.id,
            total=titulo1.precio,
            clave_idempotencia=str(uuid.uuid4()),
            boleta_enviada=True,
        )
        sesion.add(pedido_2)
        sesion.commit()
        sesion.refresh(pedido_2)

        sesion.add_all(
            [
                ItemPedido(
                    pedido_id=pedido_2.id,
                    titulo_id=titulo1.id,
                    nombre_titulo=titulo1.nombre,
                    precio_unitario=titulo1.precio,
                ),
                ItemBiblioteca(
                    usuario_id=usuario_prueba2.id,
                    titulo_id=titulo1.id,
                    pedido_id=pedido_2.id,
                ),
            ]
        )

        # crear Deseados (Para probar el panel de populares)
        sesion.add_all(
            [
                Deseado(usuario_id=usuario_prueba1.id, titulo_id=titulo3.id),
                Deseado(
                    usuario_id=usuario_prueba2.id, titulo_id=titulo3.id
                ),  # Farm simulator sera el mas deseado
                Deseado(usuario_id=usuario_prueba2.id, titulo_id=titulo2.id),
            ]
        )
        sesion.commit()

        logger.info("Datos semilla cargados exitosamente en la base de datos")
