"""Dependencias de autenticacion y autorizacion por rol"""

from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlmodel import Session

from app.base_datos.sesion import obtener_sesion
from app.configuracion.errores import AccesoDenegadoError, NoAutenticadoError
from app.modelos.usuario import Usuario
from app.repositorios.usuario_repositorio import (
    CodigoVerificacionRepositorio,
    TokenRevocadoRepositorio,
    UsuarioRepositorio,
)
from app.servicios.auth_servicio import AuthServicio
from app.utilidades.seguridad import decodificar_token

SesionDep = Annotated[Session, Depends(obtener_sesion)]

esquema_bearer = HTTPBearer(auto_error=False)


def obtener_auth_servicio(sesion: SesionDep) -> AuthServicio:
    return AuthServicio(
        UsuarioRepositorio(sesion),
        CodigoVerificacionRepositorio(sesion),
        TokenRevocadoRepositorio(sesion),
    )


AuthServicioDep = Annotated[AuthServicio, Depends(obtener_auth_servicio)]


def obtener_payload_token(
    sesion: SesionDep,
    credenciales: Annotated[
        HTTPAuthorizationCredentials | None, Depends(esquema_bearer)
    ],
) -> dict:
    """Lee el header Authorization: Bearer, valida el JWT y revisa la blacklist"""
    if credenciales is None:
        raise NoAutenticadoError("Debes enviar un token de acceso")
    payload = decodificar_token(credenciales.credentials)
    if TokenRevocadoRepositorio(sesion).esta_revocado(payload["jti"]):
        raise NoAutenticadoError("El token fue revocado, inicia sesion nuevamente")
    return payload


PayloadTokenDep = Annotated[dict, Depends(obtener_payload_token)]


def obtener_usuario_actual(sesion: SesionDep, payload: PayloadTokenDep) -> Usuario:
    usuario = UsuarioRepositorio(sesion).obtener_por_id(int(payload["sub"]))
    if usuario is None:
        raise NoAutenticadoError("El usuario del token no existe")
    if usuario.baneado:
        raise AccesoDenegadoError("La cuenta esta suspendida")
    return usuario


UsuarioActualDep = Annotated[Usuario, Depends(obtener_usuario_actual)]


def requiere_admin(usuario: UsuarioActualDep) -> Usuario:
    if usuario.rol != "admin":
        raise AccesoDenegadoError("Se requiere rol de administrador")
    return usuario


AdminDep = Annotated[Usuario, Depends(requiere_admin)]


def obtener_usuario_opcional(
    sesion: SesionDep,
    credenciales: Annotated[
        HTTPAuthorizationCredentials | None, Depends(esquema_bearer)
    ],
) -> Usuario | None:
    """Para rutas que aceptan invitados (carrito): si no hay token devuelve None."""
    if credenciales is None:
        return None
    payload = obtener_payload_token(sesion, credenciales)
    return obtener_usuario_actual(sesion, payload)


UsuarioOpcionalDep = Annotated[Usuario | None, Depends(obtener_usuario_opcional)]
