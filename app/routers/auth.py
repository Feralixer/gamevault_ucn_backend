from fastapi import APIRouter, BackgroundTasks, Request, status
from app.dependencias.pedidos import CarritoServicioDep
from app.utilidades.seguridad import decodificar_token
from app.configuracion.config import obtener_configuracion
from app.configuracion.limitador import limitador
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

LIMITE = obtener_configuracion().limite_peticiones_auth


@router.post(
    "/registro", response_model=UsuarioRespuesta, status_code=status.HTTP_201_CREATED
)
@limitador.limit(LIMITE)
def registrar(
    request: Request,
    datos: RegistroEntrada,
    servicio: AuthServicioDep,
    tareas: BackgroundTasks,
):
    usuario, codigo = servicio.registrar(datos)
    tareas.add_task(enviar_codigo_verificacion, usuario.correo, usuario.nombre, codigo)
    return usuario


@router.post("/verificar", response_model=MensajeRespuesta)
@limitador.limit(LIMITE)
def verificar(request: Request, datos: VerificacionEntrada, servicio: AuthServicioDep):
    servicio.verificar(datos.correo, datos.codigo)
    return MensajeRespuesta(mensaje="Cuenta verificada correctamente")


@router.post("/reenviar-codigo", response_model=MensajeRespuesta)
@limitador.limit(LIMITE)
def reenviar_codigo(
    request: Request,
    datos: ReenvioCodigoEntrada,
    servicio: AuthServicioDep,
    tareas: BackgroundTasks,
):
    usuario, codigo = servicio.reenviar_codigo(datos.correo)
    tareas.add_task(enviar_codigo_verificacion, usuario.correo, usuario.nombre, codigo)
    return MensajeRespuesta(mensaje="Se envio un nuevo codigo a tu correo")


@router.post("/login", response_model=TokenRespuesta)
@limitador.limit(LIMITE)
def iniciar_sesion(
    request: Request,
    datos: LoginEntrada,
    servicio: AuthServicioDep,
    carritos: CarritoServicioDep,
):
    token, segundos = servicio.iniciar_sesion(datos)
    if datos.id_invitado:
        carritos.fusionar(datos.id_invitado, int(decodificar_token(token)["sub"]))
    return TokenRespuesta(token_acceso=token, expira_en_segundos=segundos)


@router.post("/logout", response_model=MensajeRespuesta)
def cerrar_sesion(payload: PayloadTokenDep, servicio: AuthServicioDep):
    servicio.cerrar_sesion(payload)
    return MensajeRespuesta(mensaje="Sesion cerrada correctamente")


@router.get("/perfil", response_model=UsuarioRespuesta)
def perfil(usuario: UsuarioActualDep):
    return usuario
