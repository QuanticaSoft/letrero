"""Huellas propias que KiCad no trae, escritas en letrero.pretty.

- SIMCom_A7670_LGA-88_24x24mm: A7670 Series Hardware Design V1.00, figura 2 (pines, vista superior) y
  figura 4 (huella recomendada). 68 pads de 0.6 x 0.8 mm a 1.0 mm de paso en el anillo exterior, con
  el centro a 0.6 mm del borde y de 4 a 20 mm desde la esquina; 20 pads de masa de 2.1 mm en una
  rejilla de 3.8 mm. Las dos "Forbidden Area" de la figura 4 son zonas sin cobre en la capa superior.
"""
from pathlib import Path

LADO = 24.0
PAD_EXT = (0.8, 0.6)  # perpendicular y paralelo al borde
PAD_INT = 2.1
PASO_INT = 3.8
# Rejilla interior vista desde arriba: (columna, fila) de -2 a 2, fila -2 arriba
PADS_INTERIORES = {
    69: (-2, -2), 84: (-1, -2), 83: (0, -2), 82: (1, -2), 81: (2, -2),
    70: (-2, -1), 88: (0, -1), 80: (2, -1),
    71: (-2, 0), 85: (-1, 0), 87: (1, 0), 79: (2, 0),
    72: (-2, 1), 86: (0, 1), 78: (2, 1),
    73: (-2, 2), 74: (-1, 2), 75: (0, 2), 76: (1, 2), 77: (2, 2),
}
# (x0, y0, x1, y1) desde el centro, Y hacia abajo como en KiCad
SIN_COBRE = [(-10.9, -8.75, -9.4, -7.25), (1.3, 1.9, 3.7, 4.3)]


def pads_a7670() -> list[tuple[int, float, float, float, float]]:
    """(número, x, y, ancho, alto) en mm, origen al centro, vista superior."""
    c = LADO / 2 - 0.6
    pads = []
    for k in range(17):
        d = -8 + k
        pads.append((1 + k, -c, d, *PAD_EXT))  # izquierda, de arriba abajo
        pads.append((18 + k, d, c, PAD_EXT[1], PAD_EXT[0]))  # abajo, de izquierda a derecha
        pads.append((35 + k, c, -d, *PAD_EXT))  # derecha, de abajo arriba
        pads.append((52 + k, -d, -c, PAD_EXT[1], PAD_EXT[0]))  # arriba, de derecha a izquierda
    for n, (col, fila) in PADS_INTERIORES.items():
        pads.append((n, col * PASO_INT, fila * PASO_INT, PAD_INT, PAD_INT))
    return sorted(pads)


def _rect(x0, y0, x1, y1, capa, ancho=0.1):
    return (f'  (fp_rect (start {x0:g} {y0:g}) (end {x1:g} {y1:g}) (stroke (width {ancho:g}) (type solid)) '
            f'(fill no) (layer "{capa}"))')


def a7670() -> str:
    m = LADO / 2
    lineas = [
        '(footprint "SIMCom_A7670_LGA-88_24x24mm" (version 20241229) (generator "letrero")',
        '  (layer "F.Cu")',
        '  (descr "SIMCom A7670 LGA-88 24x24 mm, A7670 Series Hardware Design V1.00 fig. 4")',
        '  (attr smd)',
        '  (property "Reference" "REF**" (at 0 -13.8 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))',
        '  (property "Value" "A7670SA" (at 0 13.8 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))',
        _rect(-m, -m, m, m, "F.Fab"),
        _rect(-m - 0.5, -m - 0.5, m + 0.5, m + 0.5, "F.CrtYd", 0.05),
        _rect(-m - 0.2, -m - 0.2, m + 0.2, m + 0.2, "F.SilkS", 0.12),
        f'  (fp_circle (center {-m - 0.8:g} {-8:g}) (end {-m - 0.55:g} {-8:g}) (stroke (width 0.25) (type solid)) '
        '(fill yes) (layer "F.SilkS"))',
    ]
    for n, x, y, w, h in pads_a7670():
        lineas.append(f'  (pad "{n}" smd rect (at {x:g} {y:g}) (size {w:g} {h:g}) (layers "F.Cu" "F.Paste" "F.Mask"))')
    for x0, y0, x1, y1 in SIN_COBRE:
        lineas.append(
            '  (zone (net 0) (net_name "") (layer "F.Cu") (hatch edge 0.5) (connect_pads (clearance 0)) '
            '(min_thickness 0.25) (keepout (tracks not_allowed) (vias not_allowed) (pads not_allowed) '
            '(copperpour not_allowed) (footprints allowed)) (fill (thermal_gap 0.5) (thermal_bridge_width 0.5)) '
            f'(polygon (pts (xy {x0:g} {y0:g}) (xy {x1:g} {y0:g}) (xy {x1:g} {y1:g}) (xy {x0:g} {y1:g}))))')
    lineas.append(")")
    return "\n".join(lineas) + "\n"


HUELLAS = {"SIMCom_A7670_LGA-88_24x24mm": a7670}


def escribir(carpeta: Path) -> None:
    carpeta.mkdir(parents=True, exist_ok=True)
    for nombre, f in HUELLAS.items():
        (carpeta / f"{nombre}.kicad_mod").write_text(f(), encoding="utf-8")


def tablas_de_librerias(proyecto: Path) -> None:
    """sym-lib-table y fp-lib-table del proyecto: KiCad encuentra solo las librerías propias."""
    proyecto.mkdir(parents=True, exist_ok=True)
    (proyecto / "sym-lib-table").write_text(
        '(sym_lib_table\n  (version 7)\n  (lib (name "letrero")(type "KiCad")'
        '(uri "${KIPRJMOD}/../letrero.kicad_sym")(options "")(descr "Símbolos del letrero"))\n)\n', encoding="utf-8")
    (proyecto / "fp-lib-table").write_text(
        '(fp_lib_table\n  (version 7)\n  (lib (name "letrero")(type "KiCad")'
        '(uri "${KIPRJMOD}/../letrero.pretty")(options "")(descr "Huellas del letrero"))\n)\n', encoding="utf-8")
