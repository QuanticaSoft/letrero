import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from comun.lamina import Lamina  # noqa: E402

import params as p  # noqa: E402

PROYECTO = "LETRERO LED SOLAR VMS — FASE 3: ELECTRÓNICA"


def nueva(codigo: str, titulo: str) -> Lamina:
    """Diagramas sin escala: se dibujan en mm de papel (escala 1)."""
    return Lamina(codigo, titulo, 1, PROYECTO, p.REVISION)


def caja(l: Lamina, x, y, ancho, alto, titulo, lineas=(), capa="CONTORNO", alto_texto=2.0):
    """Bloque con título en negrita (más alto) y líneas de detalle; (x, y) es la esquina inferior izquierda."""
    l.rect(x, y, ancho, alto, capa)
    l.texto(x + 2, y + alto - 4.5, titulo, 2.6)
    for i, linea in enumerate(lineas):
        l.texto(x + 2, y + alto - 8.5 - i * alto_texto * 1.55, linea, alto_texto)
    return (x, y, ancho, alto)


def flecha(l: Lamina, puntos, texto="", capa="CONTORNO", doble=False):
    l.polilinea(puntos, capa=capa)
    _punta(l, puntos[-2], puntos[-1], capa)
    if doble:
        _punta(l, puntos[1], puntos[0], capa)
    if texto:
        (x1, y1), (x2, y2) = puntos[-2], puntos[-1]
        l.texto((x1 + x2) / 2 + 1, (y1 + y2) / 2 + 0.8, texto, 1.8)


def _punta(l, desde, hasta, capa):
    import math

    ang = math.atan2(hasta[1] - desde[1], hasta[0] - desde[0])
    a, d = math.radians(20), 2.5
    p1 = (hasta[0] - d * math.cos(ang - a), hasta[1] - d * math.sin(ang - a))
    p2 = (hasta[0] - d * math.cos(ang + a), hasta[1] - d * math.sin(ang + a))
    l.polilinea([p1, hasta, p2], cerrada=True, capa=capa)
