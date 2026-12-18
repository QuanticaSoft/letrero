"""Plan de colocación de la PCB del módulo (coordenadas del módulo en mm, origen al centro, Y hacia arriba).

Cara frontal: los LED en racimos de 4 alrededor del centro de cada píxel.
Dorso: todo lo demás, en las 7 franjas libres que quedan entre filas de píxeles.
El script de KiCad (kicad_placa.py) empaqueta cada grupo con el tamaño real de su
huella a partir de la X inicial que se da aquí.
"""
import params as p

ANCHO, ALTO = p.MODULO_MM
FRANJAS = {b: p.MODULO_MM[1] / 2 - p.PASO * (b + 1) for b in range(p.MODULO_PX[1] - 1)}  # y del centro


def centro_pixel(fila: int, col: int) -> tuple[float, float]:
    return ((col - (p.MODULO_PX[0] - 1) / 2) * p.PASO, ((p.MODULO_PX[1] - 1) / 2 - fila) * p.PASO)


def leds(conectividad: dict) -> dict:
    fijos = {}
    for ref in conectividad:
        if ref.startswith("D") and len(ref) == 6:  # D g f cc k: grupo, fila, columna, LED
            grupo = "AB"[int(ref[1]) - 1]
            fila, col, k = int(ref[2]), int(ref[3:5]), int(ref[5])
            cx, cy = centro_pixel(fila, col)
            dx, dy = p.POSICIONES_RACIMO[(grupo, k)]
            fijos[ref] = {"x": cx + dx, "y": cy + dy, "rot": 0, "lado": "F"}
    return fijos


def driver(grupo: str, fila: int) -> str:
    return f"U{'AB'.index(grupo) + 1}0{fila + 1}"


def plan(conectividad: dict) -> dict:
    fijos = leds(conectividad)
    for i, (x, y) in enumerate(p.AGUJEROS_MODULO):
        fijos[f"H{i + 1}"] = {"x": x, "y": y, "rot": 0, "lado": "F"}
    # J2 girada 180°: los dos pads de GND quedan hacia afuera y el bus de 24 V va recto entre los pads 1
    for ref, (x, y), rot in (("J1", p.BORNERAS_XY[0], 0), ("J2", p.BORNERAS_XY[1], 180),
                             ("J3", p.IDC_ENTRADA_XY, 90), ("J4", p.IDC_SALIDA_XY, 90)):
        fijos[ref] = {"x": x, "y": y, "rot": rot, "lado": "B"}

    # (franja, ref del dueño, x inicial): el dueño va primero y sus pasivos detrás, hacia +X
    inicios = []
    for fila in range(p.MODULO_PX[1] - 1):
        inicios += [(fila, driver("A", fila), -134), (fila, driver("B", fila), 105)]
    inicios += [(6, driver("A", 7), -116), (6, "U5", -98), (6, driver("B", 7), 20),
                (2, "U1", -112), (2, "U2", 38), (4, "U3", -112), (4, "U4", 38), (3, "J1", -62)]
    miembros = {dueño: [] for _, dueño, _ in inicios}
    for ref, d in sorted(conectividad.items()):
        if d.get("grupo") in miembros:
            miembros[d["grupo"]].append(ref)
    grupos = []
    for franja, dueño, x0 in inicios:
        refs = ([] if dueño in fijos else [dueño]) + miembros[dueño]
        grupos.append({"franja": franja, "y": FRANJAS[franja], "x0": x0, "dueño": dueño, "refs": refs})
    sueltos = sorted(set(conectividad) - set(fijos) - {r for g in grupos for r in g["refs"]})
    return {"contorno": (ANCHO, ALTO), "fijos": fijos, "grupos": grupos, "sueltos": sueltos,
            "diametro_agujero": p.DIAMETRO_AGUJERO}
