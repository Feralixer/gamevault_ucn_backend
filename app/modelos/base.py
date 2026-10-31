"""Utilidades comunes para los modelos."""

from datetime import UTC, datetime


def ahora() -> datetime:
    """Fecha y hora actual en UTC."""
    return datetime.now(UTC)
