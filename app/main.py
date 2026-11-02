"""Punto de entrada de la API de GameVault UCN."""

from contextlib import asynccontextmanager
from app.base_datos.seeder import poblar_base_datos
from fastapi import FastAPI

from app.base_datos.sesion import motor
from app.configuracion.config import obtener_configuracion
from app.configuracion.limitador import limitador
from app.configuracion.manejadores_errores import registrar_manejadores_errores
from app.configuracion.registro import configurar_registro, obtener_logger
from app.routers import admin_usuarios, auth, catalogo, comunidad, pedidos
from app.tareas.mantenimiento import crear_planificador

configurar_registro()
logger = obtener_logger("app")


@asynccontextmanager
async def ciclo_de_vida(app: FastAPI):
    poblar_base_datos()
    planificador = crear_planificador()
    planificador.start()
    logger.info("Aplicacion iniciada", extra={"evento": "inicio"})
    yield
    planificador.shutdown()
    motor.dispose()
    logger.info("Aplicacion detenida", extra={"evento": "cierre"})


app = FastAPI(
    title=obtener_configuracion().nombre_app,
    description="API REST de GameVault UCN, plataforma de distribucion digital de videojuegos.",
    version="1.0.0",
    lifespan=ciclo_de_vida,
)

app.state.limiter = limitador
registrar_manejadores_errores(app)

app.include_router(auth.router)
app.include_router(admin_usuarios.router)
app.include_router(comunidad.router)
app.include_router(catalogo.router)
app.include_router(pedidos.router)


@app.get("/", tags=["Inicio"])
def inicio():
    return {"mensaje": "API GameVault UCN funcionando", "documentacion": "/docs"}
