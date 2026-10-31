"""Registro, verificacion, login y logout"""

from datetime import UTC, datetime, timedelta

from app.configuracion.config import obtener_configuracion
from app.configuracion.errores import (
    AccesoDenegadoError,
    ConflictoError,
    NoAutenticadoError,
    NoEncontradoError,
    ReglaNegocioError,
    SolicitudInvalidaError,
)
from app.configuracion.registro import obtener_logger
from app.esquemas.usuario import LoginEntrada, RegistroEntrada
from app.modelos.base import a_utc, ahora
from app.modelos.usuario import CodigoVerificacion, Usuario
from app.repositorios.usuario_repositorio import (
    CodigoVerificacionRepositorio,
    TokenRevocadoRepositorio,
    UsuarioRepositorio,
)
from app.utilidades.seguridad import (
    crear_token_acceso,
    generar_codigo_verificacion,
    hashear_contrasena,
    verificar_contrasena,
)

configuracion = obtener_configuracion()
logger = obtener_logger("auth")


class AuthServicio:
    def __init__(
        self,
        usuarios: UsuarioRepositorio,
        codigos: CodigoVerificacionRepositorio,
        tokens: TokenRevocadoRepositorio,
    ) -> None:
        self.usuarios = usuarios
        self.codigos = codigos
        self.tokens = tokens

    def registrar(self, datos: RegistroEntrada) -> tuple[Usuario, str]:
        """Crea el usuario sin verificar y devuelve el codigo para enviarlo por correo"""
        if self.usuarios.obtener_por_correo(datos.correo):
            raise ConflictoError("El correo ya esta registrado")

        usuario = self.usuarios.guardar(
            Usuario(
                nombre=datos.nombre,
                correo=datos.correo,
                contrasena_hash=hashear_contrasena(datos.contrasena),
            )
        )
        codigo = self._crear_codigo(usuario)
        logger.info(
            "Usuario registrado",
            extra={"evento": "registro", "datos": {"usuario_id": usuario.id}},
        )
        return usuario, codigo

    def reenviar_codigo(self, correo: str) -> tuple[Usuario, str]:
        usuario = self._obtener_por_correo(correo)
        if usuario.verificado:
            raise ConflictoError("La cuenta ya esta verificada")
        return usuario, self._crear_codigo(usuario)

    def verificar(self, correo: str, codigo_ingresado: str) -> None:
        usuario = self._obtener_por_correo(correo)
        if usuario.verificado:
            raise ConflictoError("La cuenta ya esta verificada")

        codigo = self.codigos.obtener_por_usuario(usuario.id)
        if codigo is None:
            raise NoEncontradoError("No hay un codigo pendiente, solicita uno nuevo")
        if codigo.bloqueado:
            raise AccesoDenegadoError(
                "Verificacion bloqueada por exceso de intentos, solicita un nuevo codigo"
            )
        if a_utc(codigo.expira_en) < ahora():
            raise ReglaNegocioError("El codigo expiro, solicita uno nuevo")

        if not verificar_contrasena(codigo_ingresado, codigo.codigo_hash):
            codigo.intentos += 1
            restantes = configuracion.codigo_max_intentos - codigo.intentos
            if restantes <= 0:
                codigo.bloqueado = True
                self.codigos.guardar(codigo)
                logger.warning(
                    "Verificacion bloqueada",
                    extra={
                        "evento": "verificacion_bloqueada",
                        "datos": {"usuario_id": usuario.id},
                    },
                )
                raise AccesoDenegadoError(
                    "Verificacion bloqueada por exceso de intentos, solicita un nuevo codigo"
                )
            self.codigos.guardar(codigo)
            raise SolicitudInvalidaError(
                f"Codigo incorrecto, te quedan {restantes} intentos"
            )

        usuario.verificado = True
        self.usuarios.guardar(usuario)
        self.codigos.eliminar(codigo)
        logger.info(
            "Cuenta verificada",
            extra={"evento": "verificacion", "datos": {"usuario_id": usuario.id}},
        )

    def iniciar_sesion(self, datos: LoginEntrada) -> tuple[str, int]:
        usuario = self.usuarios.obtener_por_correo(datos.correo)
        if usuario is None or not verificar_contrasena(
            datos.contrasena, usuario.contrasena_hash
        ):
            logger.warning(
                "Login fallido",
                extra={"evento": "login_fallido", "datos": {"correo": datos.correo}},
            )
            raise NoAutenticadoError("Correo o contrasena incorrectos")
        if usuario.baneado:
            raise AccesoDenegadoError("La cuenta esta suspendida")
        if not usuario.verificado:
            raise AccesoDenegadoError(
                "Debes verificar tu correo antes de iniciar sesion"
            )

        logger.info(
            "Login exitoso",
            extra={"evento": "login", "datos": {"usuario_id": usuario.id}},
        )
        return crear_token_acceso(usuario.id, usuario.rol)

    def cerrar_sesion(self, payload: dict) -> None:
        """Agrega el jti del token a la blacklist hasta que expire."""
        self.tokens.revocar(payload["jti"], datetime.fromtimestamp(payload["exp"], UTC))
        logger.info(
            "Logout",
            extra={"evento": "logout", "datos": {"usuario_id": payload["sub"]}},
        )

    def _obtener_por_correo(self, correo: str) -> Usuario:
        usuario = self.usuarios.obtener_por_correo(correo)
        if usuario is None:
            raise NoEncontradoError("No existe un usuario con ese correo")
        return usuario

    def _crear_codigo(self, usuario: Usuario) -> str:
        """Genera un codigo nuevo y lo guarda hasheado"""
        codigo_plano = generar_codigo_verificacion()
        codigo = self.codigos.obtener_por_usuario(usuario.id) or CodigoVerificacion(
            usuario_id=usuario.id, codigo_hash="", expira_en=ahora()
        )
        codigo.codigo_hash = hashear_contrasena(codigo_plano)
        codigo.expira_en = ahora() + timedelta(
            minutes=configuracion.codigo_minutos_expiracion
        )
        codigo.intentos = 0
        codigo.bloqueado = False
        self.codigos.guardar(codigo)
        return codigo_plano
