"""Hash de contrasenas con bcrypt y creacion/validacion de JWT"""

import secrets
import uuid
from datetime import timedelta

import bcrypt
import jwt

from app.configuracion.config import obtener_configuracion
from app.configuracion.errores import NoAutenticadoError
from app.modelos.base import ahora

configuracion = obtener_configuracion()


def hashear_contrasena(contrasena: str) -> str:
    """Genera el hash bcrypt (incluye algoritmo, costo, salt y huella)"""
    return bcrypt.hashpw(contrasena.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verificar_contrasena(contrasena: str, contrasena_hash: str) -> bool:
    return bcrypt.checkpw(contrasena.encode("utf-8"), contrasena_hash.encode("utf-8"))


def generar_codigo_verificacion() -> str:
    """Codigo numerico de 6 digitos."""
    return f"{secrets.randbelow(1_000_000):06d}"


def crear_token_acceso(usuario_id: int, rol: str) -> tuple[str, int]:
    """Crea un JWT firmado con HS256. Devuelve el token y su duracion en segundos"""
    minutos = configuracion.jwt_minutos_expiracion
    emitido = ahora()
    payload = {
        "sub": str(usuario_id),
        "rol": rol,
        "jti": uuid.uuid4().hex,  # identificador unico para usarlo en el backlist de tokens
        "iat": emitido,
        "exp": emitido + timedelta(minutes=minutos),
    }
    token = jwt.encode(
        payload, configuracion.jwt_clave_secreta, algorithm=configuracion.jwt_algoritmo
    )
    return token, minutos * 60


def decodificar_token(token: str) -> dict:
    """Valida firma y expiracion. Lanza NoAutenticadoError si el token no es valido"""
    try:
        return jwt.decode(
            token,
            configuracion.jwt_clave_secreta,
            algorithms=[configuracion.jwt_algoritmo],
        )
    except jwt.ExpiredSignatureError as error:
        raise NoAutenticadoError("El token expiro, inicia sesion nuevamente") from error
    except jwt.InvalidTokenError as error:
        raise NoAutenticadoError("Token invalido") from error
