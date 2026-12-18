"""Composición de mensajes sobre la matriz completa y catálogo de mensajes tipo."""
from dataclasses import dataclass, field

import params as p
from matriz import pictogramas as pg
from matriz.fuentes import ancho_texto, caracteres_por_linea, dibujar_texto, normalizar
from matriz.lienzo import Lienzo

LADO_PICTOGRAMA_CON_TEXTO = 44
FUENTES = {"urbana": p.FUENTE_URBANA, "carretera": p.FUENTE_CARRETERA}


@dataclass
class Mensaje:
    nombre: str
    lineas: list[str] = field(default_factory=list)
    fuente: str = "urbana"
    pictogramas: list[tuple[str, dict]] = field(default_factory=list)  # (nombre, opciones)
    pictograma_a_pantalla_completa: bool = False


class TextoDemasiadoLargo(ValueError):
    pass


def componer(m: Mensaje) -> Lienzo:
    cols, filas = p.MATRIZ
    lienzo = Lienzo(cols, filas)
    x_texto = 0
    if m.pictogramas:
        if m.pictograma_a_pantalla_completa:
            nombre, opciones = m.pictogramas[0]
            pg.CATALOGO[nombre](pg.Region(lienzo, 0, 0, cols, filas), **opciones)
        else:
            # Con texto al lado, el pictograma se achica para dejar 4 caracteres urbanos
            n = len(m.pictogramas)
            lado = LADO_PICTOGRAMA_CON_TEXTO if m.lineas else min(filas, cols // n)
            y0 = (filas - lado) // 2
            for k, (nombre, opciones) in enumerate(m.pictogramas):
                x0 = k * (lado + 2) if m.lineas else (cols - n * lado) // 2 + k * lado
                pg.CATALOGO[nombre](pg.Region(lienzo, x0, y0, lado, lado), **opciones)
            x_texto = len(m.pictogramas) * (lado + 2)
    if m.lineas:
        f = FUENTES[m.fuente]
        if len(m.lineas) > f["lineas"]:
            raise TextoDemasiadoLargo(f"{m.nombre}: {len(m.lineas)} líneas; máximo {f['lineas']}")
        disponible = cols - x_texto
        alto_bloque = len(m.lineas) * f["filas"] + (len(m.lineas) - 1) * f["interlinea"]
        y = (filas - alto_bloque) // 2
        for linea in m.lineas:
            ancho = ancho_texto(linea, f)
            if ancho > disponible:
                raise TextoDemasiadoLargo(
                    f"{m.nombre}: '{normalizar(linea)}' mide {ancho} px; hay {disponible} "
                    f"(máx. {caracteres_por_linea(f, disponible)} caracteres)")
            dibujar_texto(lienzo, linea, x_texto + (disponible - ancho) // 2, y, f)
            y += f["filas"] + f["interlinea"]
    return lienzo


CATALOGO = [
    Mensaje("Obras: 3 líneas urbano", ["TRABAJOS", "A 150 M", "REDUZCA"], "urbana"),
    Mensaje("Precaución: carretera", ["OBRAS", "500 M"], "carretera"),
    Mensaje("Desvío: carretera", ["DESVIO", "A 1 KM"], "carretera"),
    Mensaje("Velocidad 40 + obras", pictogramas=[("velocidad_maxima", {"kmh": 40}), ("hombres_trabajando", {})]),
    Mensaje("Velocidad 60 + texto", ["MAX", "KM/H"], "urbana", [("velocidad_maxima", {"kmh": 60})]),
    Mensaje("Chevrones a la izquierda", pictogramas=[("chevrones", {"derecha": False})],
            pictograma_a_pantalla_completa=True),
    Mensaje("Peligro + texto", ["NO", "PASE"], "urbana", [("peligro", {})]),
    Mensaje("Pare", pictogramas=[("pare", {})]),
    Mensaje("Carril cerrado + flecha", pictogramas=[("carril_cerrado", {}), ("flecha", {"derecha": False})]),
    Mensaje("Curva a la derecha + texto", ["BAJE", "VEL."], "urbana", [("curva", {"derecha": True})]),
    Mensaje("Desvío a la derecha", pictogramas=[("desvio", {"derecha": True})]),
    Mensaje("Cuidado: urbano", ["CUIDADO", "NIÑOS", "40 KM/H"], "urbana"),
]
