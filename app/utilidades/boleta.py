"""Generacion de la boleta en PDF con reportlab"""

from io import BytesIO

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

from app.modelos.pedido import ItemPedido, Pedido


def formatear_precio(valor: int) -> str:
    return f"${valor:,}".replace(",", ".")


def generar_boleta_pdf(
    pedido: Pedido, items: list[ItemPedido], nombre_cliente: str
) -> bytes:
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    _, alto = letter
    y = alto - 60

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(50, y, "GameVault UCN - Boleta de compra")
    y -= 30
    pdf.setFont("Helvetica", 11)
    pdf.drawString(50, y, f"Codigo de compra: {pedido.codigo}")
    y -= 16
    pdf.drawString(50, y, f"Cliente: {nombre_cliente}")
    y -= 16
    pdf.drawString(50, y, f"Fecha: {pedido.fecha_creacion:%d-%m-%Y %H:%M} UTC")
    y -= 30

    pdf.setFont("Helvetica-Bold", 11)
    pdf.drawString(50, y, "Titulo")
    pdf.drawRightString(550, y, "Precio")
    y -= 6
    pdf.line(50, y, 550, y)
    y -= 16

    pdf.setFont("Helvetica", 11)
    for item in items:
        pdf.drawString(50, y, item.nombre_titulo[:70])
        pdf.drawRightString(550, y, formatear_precio(item.precio_unitario))
        y -= 16

    y -= 6
    pdf.line(50, y, 550, y)
    y -= 20
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, y, "Total")
    pdf.drawRightString(550, y, formatear_precio(pedido.total))

    pdf.showPage()
    pdf.save()
    return buffer.getvalue()
