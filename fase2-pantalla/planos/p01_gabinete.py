"""P-01: gabinete de la pantalla. Frente, dorso con el acople a la Fase 1, corte y detalle."""
import params as p
from calc.acople_fase1 import alto_oreja, perno_viga_sobre_techo
from calc.gabinete import MARGEN_VENTANA, calcular as calcular_gabinete
from planos.comun import PROYECTO, REVISION, Lamina, Vista

ESCALA = 15
W, H = p.GABINETE_ANCHO, p.GABINETE_ALTO
AW, AH = p.AREA_ACTIVA
VANO = (AW + 2 * MARGEN_VENTANA, AH + 2 * MARGEN_VENTANA)
COLUMNAS_X = [-AW / 2 + (i + 0.5) * p.MODULO_MM[0] for i in range(p.MODULOS[0])]
CAJA_24V_MM = (200, 120)  # caja de fusibles del bus de 24 V (rev. B: sin fuentes de 6 V, ver Fase 3)


def _frente(l: Lamina, ox, oy):
    v = Vista(l, ox, oy)
    v.rect(-W / 2, -H / 2, W, H)
    v.rect(-VANO[0] / 2, -VANO[1] / 2, VANO[0], VANO[1], "DETALLE")
    for i in range(1, p.MODULOS[0]):
        x = -AW / 2 + i * p.MODULO_MM[0]
        v.rect_centro(x, 0, p.MONTANTE_ANCHO, VANO[1], "DETALLE")
    for j in range(1, p.MODULOS[1]):
        y = -AH / 2 + j * p.MODULO_MM[1]
        v.linea((-AW / 2, y), (AW / 2, y), "OCULTO")
    v.rect(-AW / 2, -AH / 2, AW, AH, "OCULTO")
    for sx in (-1, 1):  # orejas, por detrás del techo
        x = sx * 900
        v.rect(x - p.OREJA["ancho"] / 2, H / 2, p.OREJA["ancho"], alto_oreja() - p.OREJA["solape"])
        v.circulo((x, H / 2 + perno_viga_sobre_techo()), 5.5)
    for sx in (-1, 1):  # bisagras del marco y cerraduras
        v.rect_centro(sx * 700, H / 2 - 30, 120, 20, "DETALLE")
        v.rect_centro(sx * 700, -H / 2 + 30, 40, 20, "DETALLE")
    v.cota_h((-W / 2, H / 2), (W / 2, H / 2), H / 2 + 330)
    v.cota_h((-AW / 2, H / 2), (AW / 2, H / 2), H / 2 + 200, f"{AW:.0f} (ÁREA ACTIVA {p.MATRIZ[0]} px)")
    v.cota_h((-W / 2, -H / 2), (-AW / 2, -H / 2), -H / 2 - 150)
    v.cota_h((-AW / 2, -H / 2), (-AW / 2 + p.MODULO_MM[0], -H / 2), -H / 2 - 150)
    v.cota_v((-W / 2, -H / 2), (-W / 2, H / 2), -W / 2 - 250)
    v.cota_v((-AW / 2, -AH / 2), (-AW / 2, AH / 2), -W / 2 - 120, f"{AH:.0f} ({p.MATRIZ[1]} px)")
    v.cota_v((AW / 2, -AH / 2 + p.MODULO_MM[1]), (AW / 2, -AH / 2), W / 2 + 120)
    v.cota_v((W / 2, -H / 2), (W / 2, -AH / 2), W / 2 + 120)
    v.etiqueta((0, -AH / 2 - 5), (-150, -H / 2 - 80), f"Policarbonato {p.ESPESOR_POLICARBONATO:g} mm UV, "
                                                       f"vano {VANO[0]:.0f}x{VANO[1]:.0f}")
    v.etiqueta((-AW / 2 + p.MODULO_MM[0], 300), (-AW / 2 + 450, AH / 2 + 60),
               f"{p.MODULOS[0] - 1} montantes {p.MONTANTE_ANCHO}x{p.MONTANTE_PROF}")
    l.titulo_vista(ox, oy + H / 2 + 470, f"VISTA FRONTAL — {p.MODULOS[0]}x{p.MODULOS[1]} módulos P{p.PASO:g}")


def _dorso(l: Lamina, ox, oy, agujeros):
    """Visto desde atrás: x como en la Fase 1 (mirando el dorso)."""
    v = Vista(l, ox, oy)
    v.rect(-W / 2, -H / 2, W, H)
    for x in p.REFUERZOS_X:
        v.rect_centro(x, 0, p.REFUERZO["ancho"], H - 2 * p.ESPESOR_CHAPA_AL, "OCULTO")
    v.rect_centro(-(W / 2 - 70), -H / 2 + 230, CAJA_24V_MM[1], CAJA_24V_MM[0], "OCULTO")
    v.rect_centro(-(W / 2 - 70), 0, 110, 300, "OCULTO")
    for sx in (-1, 1):
        v.rect(sx * 900 - p.OREJA["ancho"] / 2, H / 2 - p.OREJA["solape"], p.OREJA["ancho"], alto_oreja())
    for x, z, _ in agujeros:
        v.circulo((-x, z), 5.5)
    v.etiqueta((-(W / 2 - 70), 100), (-700, H / 2 + 150), "Controlador, 4G y GPS")
    v.etiqueta((-(W / 2 - 70), -H / 2 + 230), (200, H / 2 + 150),
               f"Caja de 24 V: {p.COLUMNAS_BUS} salidas con fusible (una por columna)")
    xs = sorted({-x for x, _, u in agujeros if u == "poste"})
    zs = sorted({z for _, z, u in agujeros if u == "poste"})
    v.cota_h((xs[0], zs[0]), (xs[1], zs[0]), -H / 2 - 150, f"{xs[1] - xs[0]:.0f} POSTES BA-02")
    v.cota_v((xs[1], zs[0]), (xs[1], -H / 2), xs[1] + 140)
    for a, b in zip(zs, zs[1:]):
        v.cota_v((xs[1], b), (xs[1], a), xs[1] + 140)
    v.cota_h((-900, H / 2), (900, H / 2), H / 2 + alto_oreja() + 100, "1800 OREJAS (VIGA BA-01)")
    v.cota_v((900, H / 2), (900, H / 2 + perno_viga_sobre_techo()), 900 + 180)
    l.titulo_vista(ox, oy + H / 2 + 470, f"VISTA POSTERIOR — {len(agujeros)} pernos M10 al bastidor de la Fase 1")


def _corte(l: Lamina, ox, oy):
    """Corte vertical A-A en x = ±600: el dorso a la izquierda y la ventana a la derecha."""
    v = Vista(l, ox, oy)
    D = p.GABINETE_PROF
    v.rect(0, -H / 2, D, H)
    v.rect(p.profundidad("Chapa trasera de aluminio"), -H / 2 + 2, p.REFUERZO["prof"], H - 4, "DETALLE")
    pc0, pc1 = p.y_ventana()
    v.rect(pc0, -VANO[1] / 2, pc1 - pc0, VANO[1], "DETALLE")
    v.rect(-p.OREJA["espesor"], H / 2 - p.OREJA["solape"], p.OREJA["espesor"], alto_oreja())
    v.cota_h((0, -H / 2), (D, -H / 2), -H / 2 - 150)
    l.titulo_vista(ox + D / 2, oy + H / 2 + 470, "CORTE A-A")


def _detalle(l: Lamina, ox, oy, k):
    """Detalle B (esquina superior del corte A-A) ampliado k veces."""
    v = Vista(l, ox, oy - (H / 2) * k, k)
    D = p.GABINETE_PROF
    z0 = AH / 2 - p.MODULO_MM[1] - 30
    v.polilinea([(D, H / 2), (0, H / 2), (0, z0)])  # techo y dorso, chapa de 2 mm
    v.polilinea([(D - 30, H / 2 - 2), (2, H / 2 - 2), (2, z0)], capa="DETALLE")
    y_ref = p.profundidad("Chapa trasera de aluminio")
    v.rect(y_ref, z0, p.REFUERZO["prof"], H / 2 - 2 - z0, "DETALLE")
    y_riel = p.profundidad("Refuerzo vertical 40x40x2")
    y_mod = p.profundidad(p.RIEL["nombre"])
    for zr in (AH / 2, AH / 2 - p.MODULO_MM[1]):
        a = p.RIEL["ancho"] / 2
        v.polilinea([(y_riel, zr + a), (y_mod, zr + a), (y_mod, zr - a), (y_riel, zr - a)])
    y_pcb = p.profundidad("Bandeja trasera del módulo (drivers)")
    y_led = p.profundidad("PCB FR4")
    y_vis = p.profundidad("LED ovalado de 5 mm")
    y_fin = p.profundidad("Visera de la máscara")
    v.rect(y_mod, AH / 2 - p.MODULO_MM[1] + 1, y_pcb - y_mod, p.MODULO_MM[1] - 2, "DETALLE")
    v.rect(y_pcb, AH / 2 - p.MODULO_MM[1] + 1, y_led - y_pcb, p.MODULO_MM[1] - 2)
    for j in range(p.MODULO_PX[1]):
        zc = AH / 2 - p.PASO / 2 - j * p.PASO
        for dz in (-4, 4):
            v.rect_centro((y_led + y_vis) / 2, zc + dz, y_vis - y_led, 4.5, "DETALLE")
        v.polilinea([(y_led, zc + p.PASO / 2 - 1), (y_fin, zc + p.PASO / 2 - 3)], capa="DETALLE")
    pc0, pc1 = p.y_ventana()
    v.rect(pc0, z0, pc1 - pc0, VANO[1] / 2 - z0)
    v.polilinea([(pc1, VANO[1] / 2 - 25), (D, VANO[1] / 2 - 25), (D, H / 2), (D - 30, H / 2)], capa="CONTORNO")
    v.rect(pc1, VANO[1] / 2 - 25, D - pc1, 25, "DETALLE")
    v.rect(-p.OREJA["espesor"], H / 2 - p.OREJA["solape"], p.OREJA["espesor"], alto_oreja())
    v.circulo((-p.OREJA["espesor"] / 2, H / 2 + perno_viga_sobre_techo()), 2.5, "DETALLE")
    v.linea((-p.OREJA["espesor"] - 3, H / 2 + perno_viga_sobre_techo()), (3, H / 2 + perno_viga_sobre_techo()),
            "EJES")
    v.cota_h((0, H / 2), (D, H / 2), H / 2 + 150)
    v.cota_h((y_fin, z0), (pc0, z0), z0 - 25)
    v.cota_h((0, z0), (y_mod, z0), z0 - 25)
    v.cota_v((-p.OREJA["espesor"], H / 2), (-p.OREJA["espesor"], H / 2 + perno_viga_sobre_techo()), -40)
    v.etiqueta((y_ref + 20, z0 + 60), (-60, z0 + 40), "Refuerzo 40x40x2")
    v.etiqueta((y_riel + 7, AH / 2 - p.MODULO_MM[1] + 12), (-60, AH / 2 - p.MODULO_MM[1] - 10), p.RIEL["nombre"])
    v.etiqueta((-4, H / 2 + 100), (-60, H / 2 + 120), f"Oreja {p.OREJA['espesor']} mm, perno M10")
    v.etiqueta((y_pcb - 10, AH / 2 - 60), (D + 30, AH / 2 - 150), "Módulo P20 (ver P-02)")
    v.etiqueta((pc0 + 2, z0 + 60), (D + 30, z0 + 20), f"Policarbonato {p.ESPESOR_POLICARBONATO:g} mm")
    v.etiqueta((D - 10, VANO[1] / 2 - 10), (D + 30, H / 2 + 40), "Marco con burlete EPDM")
    l.titulo_vista(ox + D / 2 * k, oy + 38 * ESCALA, f"DETALLE B (1:{ESCALA / k:g})")


def _tabla_pesos(l: Lamina, xp, yp):
    r = calcular_gabinete()
    filas = [[nombre, f"{kg:.1f}"] for nombre, kg in r["desglose_peso"].items()]
    filas.append(["TOTAL", f"{r['peso_kg']:.1f}"])
    l.texto(xp * ESCALA, (yp + 2) * ESCALA, "PESO ESTIMADO (kg)", 2.6)
    l.tabla(xp, yp, ["Componente", "kg"], filas, [52, 16], alto_fila=4.2, alto_texto=1.9)


def lamina(agujeros) -> Lamina:
    l = Lamina("P-01", "Gabinete de la pantalla", ESCALA, PROYECTO, REVISION)
    s = ESCALA
    _frente(l, 100 * s, 196 * s)
    _dorso(l, 270 * s, 196 * s, agujeros)
    _corte(l, 375 * s, 196 * s)
    _detalle(l, 62 * s, 95 * s, 3)
    _tabla_pesos(l, 135, 140)
    l.notas(215 * s, 140 * s, [
        "NOTAS",
        "1. Gabinete de aluminio 5052 de 2 mm, plegado CNC y soldado TIG o remachado.",
        "   Tratamiento: anodizado o pintura poliéster en polvo negro mate (frente).",
        "2. Grado de protección IP65: burlete EPDM continuo en el marco; respiradero",
        "   con membrana de ePTFE en la parte inferior contra la condensación.",
        "3. Ventana de policarbonato con protección UV en las dos caras y",
        "   antirreflejo en el frente; marco abisagrado arriba con amortiguadores a gas.",
        "4. Módulos atornillados por el frente a los rieles (4 tornillos M4 cada uno).",
        "5. Pernos M10 8.8 inox. con remache roscado en los refuerzos de ±600 y en",
        "   las orejas. Patrón tomado de fase1-chata/params.py (lámina L-05).",
        "6. Rev. B: sin fuentes de 6 V; cada módulo lleva su buck y se alimenta del bus",
        "   de 24 V de su columna, que sale de la caja de fusibles bajo el controlador.",
    ], alto=2.0)
    return l
