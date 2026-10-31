"""Utilidades comunes para los modelos."""

from datetime import UTC, datetime


def ahora() -> datetime:
    """Fecha y hora actual en UTC."""
    return datetime.now(UTC)


def a_utc(fecha: datetime) -> datetime:
    """Asegura que una fecha leida de la BD tenga zona horaria UTC para poder compararla con la hora actual"""
    return fecha if fecha.tzinfo else fecha.replace(tzinfo=UTC)
