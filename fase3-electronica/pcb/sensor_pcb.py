"""PCB del sensor de luz: 30 x 20 mm, 2 capas, todo en la cara F con el OPT3001 al centro."""
import params as p
from pcb import placa

ANCHO, ALTO = p.SENSOR_MM


def plan() -> dict:
    fijos = {"U1": (0, 2, 0), "J1": (0, -ALTO / 2 + 3.6, 0), "H1": (-ANCHO / 2 + 4, 0, 0), "H2": (ANCHO / 2 - 4, 0, 0)}
    return {"contorno": (ANCHO, ALTO), "sueltos": [],
            "fijos": {r: {"x": x, "y": y, "rot": rot, "lado": "F"} for r, (x, y, rot) in fijos.items()},
            "grupos": [{"y": 7, "x0": -4.5, "dueño": "U1", "refs": ["C1", "R1", "R2"], "lado": "F"}]}


def generar(rutear: bool = False) -> dict:
    return placa.generar("sensor_luz", plan(), f"{p.PROYECTO} - Sensor de luz rev. {p.REVISION}",
                         "Generada por código (fase3-electronica/pcb). OPT3001 hacia la ventana.",
                         {}, [("GND", "F_Cu"), ("GND", "B_Cu")], rutear, planos={}, capas=2)
