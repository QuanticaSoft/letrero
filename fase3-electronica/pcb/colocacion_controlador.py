"""Plan de colocación de la tarjeta controladora (160 x 100 mm, todo en la cara F; origen al centro, Y hacia arriba).

Bordes: arriba los 6 IDC de las cadenas, abajo las borneras de campo, a la izquierda el ESP32 con la antena
afuera y el USB-C, a la derecha el módem, la SIM y el GNSS con sus U.FL al borde.
La zona de 24 V y los buck quedan abajo, lejos de la RF; el GNSS lejos de los buck.
Los pasivos de cada integrado van en una fila a su lado (campo "Grupo PCB" que pone `junto_a`).
"""
import params as p

ANCHO, ALTO = p.CONTROLADOR_MM
X0, X1, Y0, Y1 = -ANCHO / 2, ANCHO / 2, -ALTO / 2, ALTO / 2

# Borneras de 5.08 mm con la entrada del cable hacia el borde inferior: el patio llega 5.8 mm delante del pad 1
Y_BORNERAS = Y0 + 6.2
# IDC 2x5 girado 90°: el patio va de -3.7 a +6.3 mm del pad 1 en Y
Y_IDC = Y1 - 6.5
PASO_IDC = 23.0


def fijos() -> dict:
    f = {}
    for i, (x, y) in enumerate(((X0 + 4, Y0 + 4), (X1 - 4, Y0 + 4), (X0 + 4, Y1 - 4), (X1 - 4, Y1 - 4))):
        f[f"H{i + 1}"] = (x, y, 0)
    for k in range(6):
        f[f"J{11 + k}"] = ((k - 2.5) * PASO_IDC - 5.08, Y_IDC, 90)
    # El cuerpo del ESP32 está centrado en su origen: girado 90° deja la antena al ras del borde izquierdo
    f["U1"] = (X0 + 12.8, 12, 90)
    f["J2"] = (X0 + 3.4, -22, 270)
    f["SW1"] = (-46, 4, 0)
    f["SW2"] = (-46, 12, 0)
    f["J3"] = (-46, 19, 90)
    for ref, x in (("J1", -66), ("J8", -54), ("J20", -37), ("J21", -20), ("J22", -3), ("J23", 14)):
        f[ref] = (x, Y_BORNERAS, 0)
    f["J24"] = (36, Y0 + 4.2, 90)
    f["J9"] = (55, Y0 + 3.6, 0)
    f["J10"] = (64, Y0 + 3.6, 0)
    # El pin de antena del A7670 (60) queda arriba al centro; los de la SIM (30-33) abajo a la derecha
    f["U2"] = (50, 2, 0)
    f["J5"] = (50, 19, 0)
    f["J4"] = (X1 - 8, -14, 0)
    f["J6"] = (33, 8, 0)
    # SHT40 en la zona libre del centro, lejos de los buck y del módem, para que mida el aire del gabinete
    f["U6"] = (-24, 14, 0)
    f["U3"] = (66, 28, 0)
    f["J7"] = (X1 - 3, 28, 0)
    return {ref: {"x": x, "y": y, "rot": rot, "lado": "F"} for ref, (x, y, rot) in f.items()}


# (y, x inicial, dueño, piezas extra que no son pasivos): el dueño va primero si no está fijo
FILAS = [
    # Fila de abajo, sobre las borneras: entrada de batería, INA226, RS-485, CAN, puertas y salidas de 24 V
    (-31.5, -77, "D1", ["D2"]),
    (-31.5, None, "U7", []),
    (-31.5, None, "U8", ["JP1"]),
    (-31.5, None, "U9", ["JP2"]),
    (-31.5, None, "J22", []),
    (-31.5, None, "J23", ["Q4", "Q5", "D6", "D7"]),
    (-21, -70, "U15", []),
    (-21, -1, "U14", []),
    (-14.5, -69, "J2", ["U16"]),
    (-3, -72, "U1", []),
    (-3, -36, "U4", []),
    (-11, -36, "U5", []),
    (10, -27, "U6", []),
    (-14, 24, "U2", ["Q1", "Q2", "Q3"]),
    (21, 56, "U3", []),
    (24, 39, "J5", []),
    (23, 18, "U13", []),
    (-27.5, 63, "J4", []),
    (31, -72, "U10", []),
    (31, None, "U11", []),
    (31, None, "U12", []),
] + [(37, (k - 2.5) * PASO_IDC - 3, f"J{11 + k}", []) for k in range(6)]  # pull-up de FALLA bajo cada IDC


def plan(conectividad: dict) -> dict:
    fij = fijos()
    miembros: dict[str, list[str]] = {}
    for ref, d in sorted(conectividad.items(), key=lambda kv: (kv[0][0], int("".join(c for c in kv[0] if c.isdigit()) or 0))):
        if d.get("grupo"):
            miembros.setdefault(d["grupo"], []).append(ref)
    grupos, usados = [], set(fij)
    for y, x0, dueño, extra in FILAS:
        refs = [] if dueño in fij else [dueño]
        for r in extra:
            refs += ([] if r in fij else [r]) + miembros.get(r, [])
        refs += miembros.get(dueño, [])
        refs = [r for r in dict.fromkeys(refs) if r not in usados and r in conectividad]
        usados.update(refs)
        grupos.append({"y": y, "x0": x0, "dueño": dueño, "refs": refs, "lado": "F"})
    sueltos = sorted(set(conectividad) - usados)
    return {"contorno": (ANCHO, ALTO), "fijos": fij, "grupos": grupos, "sueltos": sueltos}
