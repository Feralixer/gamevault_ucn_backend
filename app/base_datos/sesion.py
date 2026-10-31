"""Motor de SQLModel y sesion por peticion."""

from collections.abc import Iterator

from sqlalchemy import event
from sqlmodel import Session, create_engine

from app.configuracion.config import obtener_configuracion

motor = create_engine(
    obtener_configuracion().url_base_datos,
    connect_args={"check_same_thread": False},
)


@event.listens_for(motor, "connect")
def activar_llaves_foraneas(conexion, _registro) -> None:
    """SQLite no valida las llaves foraneas si no se activa en cada conexion"""
    cursor = conexion.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


def obtener_sesion() -> Iterator[Session]:
    """Entrega una sesion por peticion y la cierra al terminar"""
    with Session(motor) as sesion:
        yield sesion
