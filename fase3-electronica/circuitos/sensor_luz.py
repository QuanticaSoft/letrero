"""Placa satélite del sensor de luz OPT3001: una detrás de la ventana (frontal) y otra en el dorso.

La dirección I2C se fija con un puente de 0 Ω: R1 → ADDR a VDD (0x45, frontal),
R2 → ADDR a SCL (0x47, trasero). Se monta uno solo.
"""
from skidl import Net

from circuitos.base import bandera, pasivo, pieza, sin_conexion


def circuito(posicion: str = "frontal") -> dict:
    gnd, v33, sda, scl, addr = Net("GND"), Net("+3V3"), Net("SDA"), Net("SCL"), Net("ADDR")
    u = pieza("OPT3001")
    u.ref = "U1"
    u[1, 3, 7] += v33, gnd, gnd
    u[2, 4, 6] += addr, scl, sda
    sin_conexion(u, "INT")
    bandera(gnd, v33)
    c = pasivo("C", "100nF")
    c[1, 2] += v33, gnd
    for ref, destino, usa in (("R1", v33, posicion == "frontal"), ("R2", scl, posicion == "trasero")):
        r = pasivo("R", "0", dnp=not usa, nota="elige la dirección I2C")
        r.ref = ref
        r[1, 2] += addr, destino
    j = pieza("JST4")
    j.ref = "J1"
    j[1, 2, 3, 4] += gnd, v33, sda, scl
    for i in range(2):
        h = pieza("AGUJERO_M3")
        h.ref = f"H{i + 1}"
    return {"gnd": gnd}
