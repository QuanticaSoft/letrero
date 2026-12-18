"""Pictogramas viales para la matriz monocroma ámbar.

Cada pictograma se define en coordenadas unitarias (u, v) en [0, 1], con v
hacia abajo, y se rasteriza en una región de cualquier tamaño. En ámbar no
hay rojo, así que el anillo de la señal de velocidad se distingue solo por
la forma.
"""
from math import cos, radians, sin

import params as p
from matriz.fuentes import ancho_texto, dibujar_texto, fuente_a_tamano
from matriz.lienzo import Lienzo


class Region:
    def __init__(self, lienzo: Lienzo, x0: float, y0: float, ancho: float, alto: float):
        self.l, self.x0, self.y0, self.w, self.h = lienzo, x0, y0, ancho, alto
        self.s = min(ancho, alto)

    def p(self, u, v):
        return self.x0 + u * self.w, self.y0 + v * self.h

    def trazo(self, puntos, ancho, cerrada=False):
        self.l.polilinea([self.p(u, v) for u, v in puntos], ancho * self.s, cerrada)

    def relleno(self, puntos):
        self.l.poligono([self.p(u, v) for u, v in puntos])

    def disco(self, u, v, r):
        self.l.disco(self.p(u, v), r * self.s)

    def anillo(self, u, v, r, ancho):
        self.l.anillo(self.p(u, v), r * self.s, ancho * self.s)

    def texto_centrado(self, texto, u, v, alto_rel, trazo_px):
        fuente = fuente_a_tamano(max(5, round(alto_rel * self.s)), trazo_px, p.FUENTE_URBANA)
        x, y = self.p(u, v)
        dibujar_texto(self.l, texto, round(x - ancho_texto(texto, fuente) / 2), round(y - fuente["filas"] / 2), fuente)


def _rombo(r: Region, ancho=0.07):
    r.trazo([(0.5, 0.03), (0.97, 0.5), (0.5, 0.97), (0.03, 0.5)], ancho, cerrada=True)


def velocidad_maxima(r: Region, kmh: int = 40):
    r.anillo(0.5, 0.5, 0.43, 0.11)
    r.texto_centrado(str(kmh), 0.5, 0.5, 0.40, 2 if r.s < 60 else 3)


def peligro(r: Region):
    r.trazo([(0.5, 0.05), (0.95, 0.9), (0.05, 0.9)], 0.09, cerrada=True)
    r.trazo([(0.5, 0.36), (0.5, 0.62)], 0.09)
    r.disco(0.5, 0.75, 0.05)


def flecha(r: Region, derecha: bool = True):
    pts = [(0.08, 0.38), (0.55, 0.38), (0.55, 0.16), (0.93, 0.5), (0.55, 0.84), (0.55, 0.62), (0.08, 0.62)]
    r.relleno(pts if derecha else [(1 - u, v) for u, v in pts])


def chevrones(r: Region, derecha: bool = False, cantidad: int = 3):
    paso = 0.8 / cantidad
    for k in range(cantidad):
        x = 0.12 + k * paso
        pts = [(x + paso * 0.6, 0.15), (x, 0.5), (x + paso * 0.6, 0.85)]
        r.trazo(pts if not derecha else [(1 - u, v) for u, v in pts], 0.11)


def pare(r: Region):
    octogono = [(0.5 + 0.46 * cos(radians(22.5 + 45 * k)), 0.5 + 0.46 * sin(radians(22.5 + 45 * k)))
                for k in range(8)]
    r.trazo(octogono, 0.06, cerrada=True)
    r.texto_centrado("PARE", 0.5, 0.5, 0.26, 2)


def hombres_trabajando(r: Region):
    _rombo(r)
    w = 0.055
    r.disco(0.45, 0.30, 0.06)
    r.trazo([(0.43, 0.38), (0.36, 0.57)], w)  # torso
    r.trazo([(0.36, 0.57), (0.29, 0.73)], w)
    r.trazo([(0.36, 0.57), (0.45, 0.72)], w)
    r.trazo([(0.42, 0.42), (0.55, 0.52)], w)  # brazos
    r.trazo([(0.63, 0.36), (0.53, 0.68)], w)  # pala
    r.relleno([(0.50, 0.76), (0.63, 0.63), (0.76, 0.76)])  # montículo


def carril_cerrado(r: Region):
    r.trazo([(0.15, 0.15), (0.85, 0.85)], 0.14)
    r.trazo([(0.85, 0.15), (0.15, 0.85)], 0.14)


def curva(r: Region, derecha: bool = True):
    _rombo(r)
    pts = [(0.42, 0.78), (0.42, 0.52), (0.46, 0.42), (0.56, 0.36)]
    cabeza = [(0.54, 0.26), (0.70, 0.34), (0.58, 0.46)]
    if not derecha:
        pts, cabeza = [(1 - u, v) for u, v in pts], [(1 - u, v) for u, v in cabeza]
    r.trazo(pts, 0.07)
    r.relleno(cabeza)


def desvio(r: Region, derecha: bool = True):
    pts = [(0.32, 0.88), (0.32, 0.45), (0.62, 0.45)]
    cabeza = [(0.60, 0.28), (0.88, 0.45), (0.60, 0.62)]
    if not derecha:
        pts, cabeza = [(1 - u, v) for u, v in pts], [(1 - u, v) for u, v in cabeza]
    r.trazo(pts, 0.12)
    r.relleno(cabeza)


CATALOGO = {
    "velocidad_maxima": velocidad_maxima,
    "peligro": peligro,
    "flecha": flecha,
    "chevrones": chevrones,
    "pare": pare,
    "hombres_trabajando": hombres_trabajando,
    "carril_cerrado": carril_cerrado,
    "curva": curva,
    "desvio": desvio,
}
