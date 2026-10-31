"""Envio de correos con Resend. Si no hay API key, el correo se simula en el log"""

import resend

from app.configuracion.config import obtener_configuracion
from app.configuracion.registro import obtener_logger

configuracion = obtener_configuracion()
logger = obtener_logger("correo")


def enviar_correo(destinatario: str, asunto: str, html: str) -> bool:
    """Envia un correo. Pensado para ejecutarse en segundo plano (BackgroundTasks)"""
    if not configuracion.resend_api_key:
        logger.info(
            "Correo simulado (sin RESEND_API_KEY)",
            extra={
                "evento": "correo_simulado",
                "datos": {"para": destinatario, "asunto": asunto, "html": html},
            },
        )
        return True

    resend.api_key = configuracion.resend_api_key
    try:
        resend.Emails.send(
            {
                "from": configuracion.correo_remitente,
                "to": [destinatario],
                "subject": asunto,
                "html": html,
            }
        )
        logger.info(
            "Correo enviado",
            extra={"evento": "correo_enviado", "datos": {"para": destinatario}},
        )
        return True
    except Exception:
        logger.exception(
            "Error al enviar correo",
            extra={"evento": "correo_error", "datos": {"para": destinatario}},
        )
        return False


def enviar_codigo_verificacion(destinatario: str, nombre: str, codigo: str) -> None:
    minutos = configuracion.codigo_minutos_expiracion
    html = (
        f"<h2>Hola {nombre}</h2>"
        f"<p>Tu codigo de verificacion de GameVault UCN es:</p>"
        f"<h1>{codigo}</h1>"
        f"<p>Expira en {minutos} minutos.</p>"
    )
    enviar_correo(destinatario, "Codigo de verificacion - GameVault UCN", html)
