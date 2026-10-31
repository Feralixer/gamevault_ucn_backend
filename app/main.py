"""Punto de entrada de la API de GameVault UCN."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.base_datos.sesion import motor
from app.configuracion.config import obtener_configuracion
from app.configuracion.manejadores_errores import registrar_manejadores_errores
from app.configuracion.registro import configurar_registro, obtener_logger
from app.routers import auth

configurar_registro()
logger = obtener_logger("app")


@asynccontextmanager
async def ciclo_de_vida(app: FastAPI):
    logger.info("Aplicacion iniciada", extra={"evento": "inicio"})
    yield
    motor.dispose()
    logger.info("Aplicacion detenida", extra={"evento": "cierre"})


app = FastAPI(
    title=obtener_configuracion().nombre_app,
    description="API REST de GameVault UCN, plataforma de distribucion digital de videojuegos.",
    version="1.0.0",
    lifespan=ciclo_de_vida,
)

registrar_manejadores_errores(app)
app.include_router(auth.router)


@app.get("/", tags=["Inicio"])
def inicio():
    return {"mensaje": "API GameVault UCN funcionando", "documentacion": "/docs"}
