"""Fuente de trazos para la matriz, escalable a cualquier altura.

Cada carácter se dibuja con polilíneas en una caja de 4 x 6 unidades (x a la
derecha, y hacia arriba). Al rasterizar se adapta a las filas, columnas y
trazo de cada fuente. Así las fuentes urbana y de carretera son la misma
tipografía y varía solo el tamaño.

Los VMS se escriben en mayúsculas y sin tildes; la Ñ conserva su virgulilla.
"""
import unicodedata

from matriz.lienzo import Lienzo

ANCHO_U, ALTO_U = 4.0, 6.0
_O = [(1, 0), (0, 1), (0, 5), (1, 6), (3, 6), (4, 5), (4, 1), (3, 0), (1, 0)]
_P = [(0, 0), (0, 6), (3, 6), (4, 5), (4, 4), (3, 3), (0, 3)]
_N = [(0, 0), (0, 6), (4, 0), (4, 6)]

GLIFOS: dict[str, list[list[tuple[float, float]]]] = {
    "A": [[(0, 0), (0, 4), (2, 6), (4, 4), (4, 0)], [(0, 2.6), (4, 2.6)]],
    "B": [[(0, 0), (0, 6), (3, 6), (4, 5), (4, 4), (3, 3), (0, 3)], [(3, 3), (4, 2), (4, 1), (3, 0), (0, 0)]],
    "C": [[(4, 5), (3, 6), (1, 6), (0, 5), (0, 1), (1, 0), (3, 0), (4, 1)]],
    "D": [[(0, 0), (0, 6), (3, 6), (4, 5), (4, 1), (3, 0), (0, 0)]],
    "E": [[(4, 6), (0, 6), (0, 0), (4, 0)], [(0, 3), (3, 3)]],
    "F": [[(4, 6), (0, 6), (0, 0)], [(0, 3), (3, 3)]],
    "G": [[(4, 5), (3, 6), (1, 6), (0, 5), (0, 1), (1, 0), (3, 0), (4, 1), (4, 3), (2, 3)]],
    "H": [[(0, 0), (0, 6)], [(4, 0), (4, 6)], [(0, 3), (4, 3)]],
    "I": [[(1, 6), (3, 6)], [(2, 6), (2, 0)], [(1, 0), (3, 0)]],
    "J": [[(4, 6), (4, 1), (3, 0), (1, 0), (0, 1)]],
    "K": [[(0, 0), (0, 6)], [(4, 6), (0, 2)], [(1.4, 3.4), (4, 0)]],
    "L": [[(0, 6), (0, 0), (4, 0)]],
    "M": [[(0, 0), (0, 6), (2, 3), (4, 6), (4, 0)]],
    "N": [_N],
    "Ñ": [[(x, y * 0.72) for x, y in _N], [(0.5, 5.5), (1.5, 6), (2.5, 5.5), (3.5, 6)]],
    "O": [_O],
    "P": [_P],
    "Q": [_O, [(2.2, 1.8), (4, 0)]],
    "R": [_P, [(2, 3), (4, 0)]],
    "S": [[(4, 5), (3, 6), (1, 6), (0, 5), (0, 4), (1, 3), (3, 3), (4, 2), (4, 1), (3, 0), (1, 0), (0, 1)]],
    "T": [[(0, 6), (4, 6)], [(2, 6), (2, 0)]],
    "U": [[(0, 6), (0, 1), (1, 0), (3, 0), (4, 1), (4, 6)]],
    "V": [[(0, 6), (0, 2), (2, 0), (4, 2), (4, 6)]],
    "W": [[(0, 6), (0, 0), (2, 3), (4, 0), (4, 6)]],
    "X": [[(0, 6), (0, 5), (4, 1), (4, 0)], [(4, 6), (4, 5), (0, 1), (0, 0)]],
    "Y": [[(0, 6), (0, 5), (2, 3), (4, 5), (4, 6)], [(2, 3), (2, 0)]],
    "Z": [[(0, 6), (4, 6), (4, 5), (0, 1), (0, 0), (4, 0)]],
    "0": [_O, [(0.6, 1), (3.4, 5)]],
    "1": [[(0.8, 4.8), (2, 6), (2, 0)], [(0.8, 0), (3.2, 0)]],
    "2": [[(0, 5), (1, 6), (3, 6), (4, 5), (4, 4), (0, 0), (4, 0)]],
    "3": [[(0, 5), (1, 6), (3, 6), (4, 5), (4, 4), (3, 3), (1.4, 3)], [(3, 3), (4, 2), (4, 1), (3, 0), (1, 0), (0, 1)]],
    "4": [[(3, 0), (3, 6), (0, 2), (0, 1.8), (4, 1.8)]],
    "5": [[(4, 6), (0, 6), (0, 3.4), (3, 3.4), (4, 2.4), (4, 1), (3, 0), (1, 0), (0, 1)]],
    "6": [[(3.6, 6), (1, 6), (0, 5), (0, 1), (1, 0), (3, 0), (4, 1), (4, 2.2), (3, 3.2), (0, 3.2)]],
    "7": [[(0, 6), (4, 6), (4, 5), (1.2, 0)]],
    "8": [[(1, 3), (0, 4), (0, 5), (1, 6), (3, 6), (4, 5), (4, 4), (3, 3), (1, 3), (0, 2), (0, 1), (1, 0), (3, 0),
           (4, 1), (4, 2), (3, 3)]],
    "9": [[(4, 2.8), (1, 2.8), (0, 3.8), (0, 5), (1, 6), (3, 6), (4, 5), (4, 1), (3, 0), (0.4, 0)]],
    "-": [[(0.8, 3), (3.2, 3)]],
    ".": [[(2, 0.2)]],
    ",": [[(2.2, 0.8), (1.6, 0)]],
    ":": [[(2, 1)], [(2, 4.6)]],
    "/": [[(0, 0), (4, 6)]],
    "!": [[(2, 6), (2, 2)], [(2, 0.2)]],
    "?": [[(0, 5), (1, 6), (3, 6), (4, 5), (4, 4), (2, 2.6), (2, 2)], [(2, 0.2)]],
    "%": [[(0, 0), (4, 6)], [(0.6, 5.2)], [(3.4, 0.8)]],
    " ": [],
}


def normalizar(texto: str) -> str:
    salida = []
    for c in texto.upper():
        if c == "Ñ":
            salida.append(c)
            continue
        base = unicodedata.normalize("NFD", c)[0]
        salida.append(base if base in GLIFOS else "?")
    return "".join(salida)


def ancho_texto(texto: str, fuente: dict) -> int:
    n = len(normalizar(texto))
    return n * fuente["columnas"] + max(0, n - 1) * fuente["espacio"]


def caracteres_por_linea(fuente: dict, columnas_disponibles: int) -> int:
    return (columnas_disponibles + fuente["espacio"]) // (fuente["columnas"] + fuente["espacio"])


def dibujar_caracter(lienzo: Lienzo, c: str, x0: float, y0: float, fuente: dict):
    """Dibuja un carácter con su esquina superior izquierda en (x0, y0) px."""
    w, h, t = fuente["columnas"], fuente["filas"], fuente["trazo"]
    sx, sy = (w - t) / ANCHO_U, (h - t) / ALTO_U

    def a_px(u, v):
        return x0 + t / 2 + u * sx, y0 + t / 2 + (ALTO_U - v) * sy

    for trazo in GLIFOS[c]:
        lienzo.polilinea([a_px(u, v) for u, v in trazo], t)


def dibujar_texto(lienzo: Lienzo, texto: str, x0: float, y0: float, fuente: dict):
    for k, c in enumerate(normalizar(texto)):
        dibujar_caracter(lienzo, c, x0 + k * (fuente["columnas"] + fuente["espacio"]), y0, fuente)


def fuente_a_tamano(filas: int, trazo: int, base: dict) -> dict:
    """Fuente derivada para textos dentro de pictogramas (p. ej. el número de una señal de velocidad)."""
    columnas = max(trazo + 2, round(filas * base["columnas"] / base["filas"]))
    return {**base, "filas": filas, "columnas": columnas, "trazo": trazo, "espacio": max(1, trazo - 1)}
