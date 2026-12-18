import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from comun.lamina import Lamina  # noqa: E402,F401

PROYECTO = "LETRERO LED SOLAR VMS — FASE 2: PANTALLA"
REVISION = "B"  # rev. B: agujeros del módulo, rieles de 50 mm y bus de 24 V (Fase 3)


class Vista:
    """Coloca geometría en mm reales en un punto de la lámina, con su propia ampliación.

    `k` > 1 sirve para los detalles: con una lámina 1:15 y k = 5, el detalle queda a 1:3.
    """

    def __init__(self, lamina: Lamina, ox: float, oy: float, k: float = 1.0):
        self.l, self.ox, self.oy, self.k = lamina, ox, oy, k

    def p(self, x, y):
        return self.ox + x * self.k, self.oy + y * self.k

    def rect(self, x, y, ancho, alto, capa="CONTORNO"):
        self.l.rect(*self.p(x, y), ancho * self.k, alto * self.k, capa)

    def rect_centro(self, cx, cy, ancho, alto, capa="CONTORNO"):
        self.l.rect_centro(*self.p(cx, cy), ancho * self.k, alto * self.k, capa)

    def linea(self, a, b, capa="CONTORNO"):
        self.l.linea(self.p(*a), self.p(*b), capa)

    def polilinea(self, puntos, cerrada=False, capa="CONTORNO"):
        self.l.polilinea([self.p(*q) for q in puntos], cerrada, capa)

    def circulo(self, c, r, capa="CONTORNO"):
        self.l.circulo(self.p(*c), r * self.k, capa)

    def _real(self, medida, texto):
        # en un detalle ampliado la cota automática mediría el dibujo, no la pieza
        return texto if texto != "<>" or self.k == 1 else f"{medida:g}"

    def cota_h(self, a, b, y, texto="<>"):
        self.l.cota_h(self.p(*a), self.p(*b), self.p(0, y)[1], self._real(round(abs(b[0] - a[0]), 1), texto))

    def cota_v(self, a, b, x, texto="<>"):
        self.l.cota_v(self.p(*a), self.p(*b), self.p(x, 0)[0], self._real(round(abs(b[1] - a[1]), 1), texto))

    def etiqueta(self, punto, destino, texto, alto=2.0):
        self.l.etiqueta(self.p(*punto), self.p(*destino), texto, alto)

    def texto(self, x, y, contenido, alto=2.2, alineacion="LEFT"):
        self.l.texto(*self.p(x, y), contenido, alto, alineacion)
