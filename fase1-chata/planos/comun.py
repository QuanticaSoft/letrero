import params as p
from comun.lamina import Lamina

PROYECTO = "LETRERO LED SOLAR VMS — FASE 1: CHATA"
REVISION = "B"  # B: mástil detrás del eje y chasis +100 mm por el peso real de la pantalla (Fase 2)


def filas_despiece(lamina: str) -> list[list[str]]:
    filas = []
    for pz in p.piezas_estructurales():
        if pz.lamina != lamina:
            continue
        perfil = pz.perfil.nombre if pz.perfil else "—"
        largo = f"{pz.largo:.0f}" if pz.largo else "—"
        filas.append([pz.codigo, pz.descripcion, perfil, largo, str(pz.cantidad), f"{pz.kg_total:.1f}"])
    return filas


def tabla_despiece(l: Lamina, xp: float, yp: float, lamina: str, extras: list[list[str]] = ()) -> float:
    filas = filas_despiece(lamina) + list(extras)
    return l.tabla(xp, yp, ["CÓD.", "DESCRIPCIÓN", "PERFIL", "LARGO", "CANT.", "kg"], filas,
                   [13, 74, 34, 14, 11, 12], alto_fila=4.2, alto_texto=1.9)


NOTAS_SOLDADURA = [
    "SOLDADURA: MIG, alambre ER70S-6 de 0.9 mm, gas Ar/CO2 (75/25).",
    "Filete continuo de 3 mm en todo el perímetro de los tubos, salvo otra indicación.",
    "Uniones del mástil y de la lanza: filete de 5 mm, perímetro completo.",
    "Limpiar escoria y salpicaduras; esmerilar los bordes vivos.",
    "ACABADO: arenado SA 2½, primer epóxico rico en zinc (75 µm),",
    "poliuretano amarillo tráfico RAL 1023 (60 µm). Sellar los extremos de los tubos.",
]


def seccion_tubo(l: Lamina, cx: float, cy: float, perfil, factor: float, etiqueta: str):
    """Sección ampliada de un tubo; `factor` agranda el dibujo para el detalle."""
    a, b = perfil.ancho * factor, perfil.alto * factor
    l.rect_centro(cx, cy, a, b)
    espesor = perfil.espesor * factor
    l.rect_centro(cx, cy, a - 2 * espesor, b - 2 * espesor, "DETALLE")
    l.texto(cx, cy - b / 2 - 4 * l.escala, etiqueta, 2.0, "CENTER")

