"""Logging estructurado en formato JSON."""

import json
import logging
from datetime import UTC, datetime


class FormateadorJson(logging.Formatter):
    """Convierte cada registro de log en una linea JSON"""

    def format(self, registro: logging.LogRecord) -> str:
        datos = {
            "fecha": datetime.now(UTC).isoformat(),
            "nivel": registro.levelname,
            "origen": registro.name,
            "mensaje": registro.getMessage(),
        }
        # Datos extra: logger.info("...", extra={"evento": "login", "datos":})
        for campo in ("evento", "datos"):
            if hasattr(registro, campo):
                datos[campo] = getattr(registro, campo)
        if registro.exc_info:
            datos["excepcion"] = self.formatException(registro.exc_info)
        return json.dumps(datos, ensure_ascii=False, default=str)


def configurar_registro() -> None:
    """Configura el logger raiz de la aplicacion"""
    manejador = logging.StreamHandler()
    manejador.setFormatter(FormateadorJson())

    raiz = logging.getLogger("gamevault")
    raiz.setLevel(logging.INFO)
    raiz.handlers = [manejador]
    raiz.propagate = False


def obtener_logger(nombre: str) -> logging.Logger:
    """Devuelve un logger hijo de 'gamevault', por ejemplo 'gamevault.auth'"""
    return logging.getLogger(f"gamevault.{nombre}")
