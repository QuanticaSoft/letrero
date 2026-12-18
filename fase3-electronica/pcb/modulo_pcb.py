"""PCB del módulo: LED en la cara F, el resto en el dorso, bus de 24 V como zona fija en F.Cu."""
import json

import params as p
from circuitos import base
from pcb import placa
from pcb.colocacion import plan


def generar(rutear: bool = False) -> dict:
    conect = json.loads((base.SALIDA_KICAD / "modulo" / "modulo_conectividad.json").read_text(encoding="utf-8"))
    # El bus de 24 V va como zona y no como pista: los extremos redondos de una pista de 10 mm
    # tocarían los pads de GND de las borneras, a 5.08 mm
    bus = {"red": "+24V", "capa": "F_Cu", "rect": (p.BORNERAS_XY[0][0] - 1.5, -p.ANCHO_BUS_24V_MM / 2,
                                                  p.BORNERAS_XY[1][0] + 1.5, p.ANCHO_BUS_24V_MM / 2)}
    return placa.generar(
        "modulo", plan(conect),
        f"{p.PROYECTO} - Módulo LED {p.MODULO_MM[0]:.0f}x{p.MODULO_MM[1]:.0f} rev. {p.REVISION}",
        "Generada por código (fase3-electronica/pcb). LED en la cara F, resto en B.",
        p.PCB_ANCHOS, p.PCB_RELLENOS, rutear, zonas_fijas=(bus,))
