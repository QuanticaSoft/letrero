"""PCB de la tarjeta controladora: 160 x 100 mm, 4 capas, todo en la cara F (un solo paso de SMT en JLCPCB)."""
import json

import params as p
from circuitos import base
from pcb import placa
from pcb.colocacion_controlador import plan

# El patio del ESP32 incluye la zona libre de la antena, que sobresale a propósito del borde izquierdo;
# el del USB-C llega hasta la boca del conector, que va al ras del borde
SOBRESALEN = ("U1", "J2")


def generar(rutear: bool = False) -> dict:
    conect = json.loads((base.SALIDA_KICAD / "controlador" / "controlador_conectividad.json").read_text(encoding="utf-8"))
    return placa.generar(
        "controlador", plan(conect),
        f"{p.PROYECTO} - Tarjeta controladora {p.CONTROLADOR_MM[0]}x{p.CONTROLADOR_MM[1]} rev. {p.REVISION}",
        "Generada por código (fase3-electronica/pcb). 4 capas: F señales, In1 GND, In2 +3V3, B señales.",
        p.PCB_ANCHOS_CONTROLADOR, p.PCB_RELLENOS_CONTROLADOR, rutear,
        planos=p.PCB_PLANOS_CONTROLADOR, permitidas_fuera=SOBRESALEN)
