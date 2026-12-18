"""Lienzo de píxeles y primitivas vectoriales.

Un píxel se enciende si su centro cae dentro de la figura. Las coordenadas
están en píxeles, con el origen arriba a la izquierda, x hacia la derecha e
y hacia abajo.
"""
from math import hypot

Punto = tuple[float, float]
TOLERANCIA = 0.05  # evita que los trazos de ancho entero queden con huecos por redondeo


class Lienzo:
    def __init__(self, columnas: int, filas: int):
        self.columnas = columnas
        self.filas = filas
        self.px = [[False] * columnas for _ in range(filas)]

    def _pintar_si(self, condicion, caja=None):
        x0, y0, x1, y1 = caja or (0, 0, self.columnas, self.filas)
        for j in range(max(0, int(y0) - 1), min(self.filas, int(y1) + 2)):
            for i in range(max(0, int(x0) - 1), min(self.columnas, int(x1) + 2)):
                if condicion(i + 0.5, j + 0.5):
                    self.px[j][i] = True

    def segmento(self, a: Punto, b: Punto, ancho: float):
        r = ancho / 2 + TOLERANCIA
        caja = (min(a[0], b[0]) - r, min(a[1], b[1]) - r, max(a[0], b[0]) + r, max(a[1], b[1]) + r)
        self._pintar_si(lambda x, y: distancia_a_segmento((x, y), a, b) <= r, caja)

    def polilinea(self, puntos: list[Punto], ancho: float, cerrada=False):
        pares = list(zip(puntos, puntos[1:])) + ([(puntos[-1], puntos[0])] if cerrada else [])
        if len(puntos) == 1:
            pares = [(puntos[0], puntos[0])]
        for a, b in pares:
            self.segmento(a, b, ancho)

    def anillo(self, c: Punto, radio: float, ancho: float):
        r = radio + ancho / 2
        self._pintar_si(lambda x, y: abs(hypot(x - c[0], y - c[1]) - radio) <= ancho / 2 + TOLERANCIA,
                        (c[0] - r, c[1] - r, c[0] + r, c[1] + r))

    def disco(self, c: Punto, radio: float):
        self._pintar_si(lambda x, y: hypot(x - c[0], y - c[1]) <= radio + TOLERANCIA,
                        (c[0] - radio, c[1] - radio, c[0] + radio, c[1] + radio))

    def poligono(self, puntos: list[Punto]):
        xs, ys = [p[0] for p in puntos], [p[1] for p in puntos]
        self._pintar_si(lambda x, y: dentro_de_poligono((x, y), puntos), (min(xs), min(ys), max(xs), max(ys)))

    def pegar(self, otro: "Lienzo", x0: int, y0: int):
        for j, fila in enumerate(otro.px):
            for i, encendido in enumerate(fila):
                if encendido and 0 <= y0 + j < self.filas and 0 <= x0 + i < self.columnas:
                    self.px[y0 + j][x0 + i] = True

    def encendidos(self) -> int:
        return sum(sum(fila) for fila in self.px)

    def como_texto(self) -> list[str]:
        return ["".join("#" if v else "." for v in fila) for fila in self.px]


def distancia_a_segmento(p: Punto, a: Punto, b: Punto) -> float:
    dx, dy = b[0] - a[0], b[1] - a[1]
    largo2 = dx * dx + dy * dy
    t = 0.0 if largo2 == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / largo2))
    return hypot(p[0] - (a[0] + t * dx), p[1] - (a[1] + t * dy))


def dentro_de_poligono(p: Punto, puntos: list[Punto]) -> bool:
    dentro = False
    x, y = p
    for (x1, y1), (x2, y2) in zip(puntos, puntos[1:] + puntos[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            dentro = not dentro
    return dentro
