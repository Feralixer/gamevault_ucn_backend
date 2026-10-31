from fastapi import APIRouter, BackgroundTasks, status

from app.dependencias.auth import AuthServicioDep, PayloadTokenDep, UsuarioActualDep
from app.esquemas.usuario import (
    LoginEntrada,
    MensajeRespuesta,
    ReenvioCodigoEntrada,
    RegistroEntrada,
    TokenRespuesta,
    UsuarioRespuesta,
    VerificacionEntrada,
)
from app.utilidades.correo import enviar_codigo_verificacion

router = APIRouter(prefix="/auth", tags=["Autenticacion"])


@router.post(
    "/registro", response_model=UsuarioRespuesta, status_code=status.HTTP_201_CREATED
)
def registrar(
    datos: RegistroEntrada, servicio: AuthServicioDep, tareas: BackgroundTasks
):
    usuario, codigo = servicio.registrar(datos)
    tareas.add_task(enviar_codigo_verificacion, usuario.correo, usuario.nombre, codigo)
    return usuario


@router.post("/verificar", response_model=MensajeRespuesta)
def verificar(datos: VerificacionEntrada, servicio: AuthServicioDep):
    servicio.verificar(datos.correo, datos.codigo)
    return MensajeRespuesta(mensaje="Cuenta verificada correctamente")


@router.post("/reenviar-codigo", response_model=MensajeRespuesta)
def reenviar_codigo(
    datos: ReenvioCodigoEntrada, servicio: AuthServicioDep, tareas: BackgroundTasks
):
    usuario, codigo = servicio.reenviar_codigo(datos.correo)
    tareas.add_task(enviar_codigo_verificacion, usuario.correo, usuario.nombre, codigo)
    return MensajeRespuesta(mensaje="Se envio un nuevo codigo a tu correo")


@router.post("/login", response_model=TokenRespuesta)
def iniciar_sesion(datos: LoginEntrada, servicio: AuthServicioDep):
    token, segundos = servicio.iniciar_sesion(datos)
    return TokenRespuesta(token_acceso=token, expira_en_segundos=segundos)


@router.post("/logout", response_model=MensajeRespuesta)
def cerrar_sesion(payload: PayloadTokenDep, servicio: AuthServicioDep):
    servicio.cerrar_sesion(payload)
    return MensajeRespuesta(mensaje="Sesion cerrada correctamente")


@router.get("/perfil", response_model=UsuarioRespuesta)
def perfil(usuario: UsuarioActualDep):
    return usuario
