"""Jobs programados con APScheduler: limpieza periodica de la base de datos"""

from datetime import timedelta

from apscheduler.schedulers.background import BackgroundScheduler
from sqlmodel import Session

from app.base_datos.sesion import motor
from app.configuracion.config import obtener_configuracion
from app.configuracion.registro import obtener_logger
from app.modelos.base import ahora
from app.repositorios.usuario_repositorio import (
    TokenRevocadoRepositorio,
    UsuarioRepositorio,
)

configuracion = obtener_configuracion()
logger = obtener_logger("tareas")


def eliminar_cuentas_no_verificadas() -> int:
    limite = ahora() - timedelta(hours=configuracion.horas_eliminar_no_verificados)
    with Session(motor) as sesion:
        cantidad = UsuarioRepositorio(sesion).eliminar_no_verificados(limite)
    logger.info(
        "Cuentas no verificadas eliminadas",
        extra={"evento": "job_no_verificados", "datos": {"cantidad": cantidad}},
    )
    return cantidad


def purgar_blacklist() -> int:
    with Session(motor) as sesion:
        cantidad = TokenRevocadoRepositorio(sesion).eliminar_expirados(ahora())
    logger.info(
        "Blacklist purgada",
        extra={"evento": "job_blacklist", "datos": {"cantidad": cantidad}},
    )
    return cantidad


def crear_planificador() -> BackgroundScheduler:
    planificador = BackgroundScheduler(timezone="UTC")
    minutos = configuracion.minutos_intervalo_tareas
    planificador.add_job(
        eliminar_cuentas_no_verificadas,
        "interval",
        minutes=minutos,
        id="eliminar_no_verificados",
    )
    planificador.add_job(
        purgar_blacklist, "interval", minutes=minutos, id="purgar_blacklist"
    )
    return planificador
