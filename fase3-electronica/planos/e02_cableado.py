"""E-02: cableado de potencia y datos de la pantalla (vista desde atrás, sin escala)."""
from planos.comun import caja, flecha, nueva, p

ANCHO_MOD, ALTO_MOD = 24, 15
X0, Y0 = 125, 85
PASO_X, PASO_Y = 30, 20


def _modulo(l, x, y, col, fila):
    l.rect(x, y, ANCHO_MOD, ALTO_MOD, "DETALLE")
    l.texto(x + 14, y + ALTO_MOD - 6, f"C{col + 1}-M{fila + 1}", 1.4)
    l.rect(x + 3, y + 3, 4, 3, "CONTORNO")
    l.rect(x + ANCHO_MOD - 7, y + 3, 4, 3, "CONTORNO")
    l.rect(x + ANCHO_MOD / 2 - 3, y + 0.5, 6, 2, "MOVIL")
    l.rect(x + ANCHO_MOD / 2 - 3, y + ALTO_MOD - 2.5, 6, 2, "MOVIL")


def lamina(calc: dict):
    l = nueva("E-02", "Cableado de potencia y datos")
    pot = calc["Alimentación"][0]
    col = pot["columnas"]
    arriba = Y0 + (p.MODULOS_POR_CADENA - 1) * PASO_Y
    for c in range(p.CADENAS):
        x = X0 + c * PASO_X
        for f in range(p.MODULOS_POR_CADENA):
            _modulo(l, x, Y0 + f * PASO_Y, c, f)
        y_pot, y_dat = 80 - c * 1.3, 70 - c * 2.4
        l.polilinea([(x + 5, arriba + 3), (x + 5, y_pot), (97, y_pot)], capa="CONTORNO")
        l.polilinea([(x + ANCHO_MOD / 2, arriba + ALTO_MOD - 0.5), (x + ANCHO_MOD / 2, y_dat), (65, y_dat)],
                    capa="MOVIL")
    l.linea((97, 125), (97, 80 - (p.CADENAS - 1) * 1.3), "CONTORNO")
    l.texto(X0, arriba + ALTO_MOD + 3,
            "PANTALLA VISTA DESDE ATRÁS: bus de 24 V (negro) y cable plano de datos (naranja)", 2.4)

    caja(l, 25, 125, 48, 40, "BATERÍA 24 V", ["LiFePO4 8S con BMS", "Seccionador general",
                                              f"Pico: {pot['i_max_bateria_a']:.0f} A (4 LED)", "Cable 25 mm² (Fase 4)"])
    caja(l, 80, 125, 34, 40, "CAJA 24 V", ["Shunt", "F1-F6:", f"{col['4 LED']['fusible_a']:g} A", "F7: 2 A",
                                           "ctrl."])
    flecha(l, [(73, 150), (80, 150)])
    caja(l, 25, 30, 40, 45, "CONTROL", ["J11-J16", "IDC 2x5", "una por", "columna"])
    flecha(l, [(88, 125), (88, 100), (45, 100), (45, 75)], "F7 2 A")

    l.texto(25, 280, "TABLA DE CABLES", 2.6)
    l.tabla(25, 277, ["Tramo", "Cable", "Protección", "Corriente (2 LED / 4 LED)"], [
        ["Batería → caja 24 V", "25 mm² (Fase 4)", "Fusible ANL de batería",
         f"{col['2 LED']['i_total_a']:.0f} / {col['4 LED']['i_total_a']:.0f} A"],
        ["Caja → módulo inferior", f"AWG {col['4 LED']['awg']} rojo/negro", f"{col['4 LED']['fusible_a']:g} A por columna",
         f"{col['2 LED']['i_columna_a']:.1f} / {col['4 LED']['i_columna_a']:.1f} A"],
        ["Módulo → módulo (puente)", f"AWG {col['4 LED']['awg']}, bornera 5.08", "Fusible 3 A en cada módulo",
         f"{col['2 LED']['i_modulo_a']:.2f} / {col['4 LED']['i_modulo_a']:.2f} A por módulo"],
        ["Caja → controlador", "AWG 18", "F7 2 A", f"{pot['i_control_pico_a']:.2f} A pico"],
        ["Controlador → columna", "Cable plano 10 hilos", "33 Ω serie, buffer", f"{p.F_RELOJ_HZ / 1e6:g} MHz"],
        ["Módulo → módulo (datos)", "Cable plano 10 hilos, 150 mm", "Buffer 74LVC245", "-"],
    ], [42, 48, 48, 52], alto_fila=4.5, alto_texto=1.9)

    l.texto(225, 280, "CONECTOR IDC 2x5", 2.6)
    l.tabla(225, 277, ["Pin", "Señal", "Pin", "Señal"],
            [[str(i), p.IDC_PINES[i], str(i + 1), p.IDC_PINES[i + 1]] for i in range(1, 10, 2)],
            [12, 22, 12, 22], alto_fila=4.3, alto_texto=1.9)
    l.notas(315, 222, [
        "NOTAS",
        f"1. Caída en la columna a 20 V de batería: {col['4 LED']['caida_v']:.2f} V (4 LED), aceptable:",
        "   cada buck regula desde 18 V.",
        "2. El bus entra al módulo inferior por J1 y sale por J2 hacia el de arriba;",
        "   las pistas del módulo llevan toda la corriente de la columna",
        f"   ({col['4 LED']['ancho_pista_mm']:.1f} mm de ancho mínimo en cobre de 2 oz).",
        "3. Los datos entran por J3 (abajo) y salen por J4 (arriba). FALLA es colector",
        "   abierto: cualquier módulo de la columna la baja si su buck pierde PG.",
        "4. Todas las tierras se unen solo en la caja de 24 V (estrella).",
        "5. Sirena, baliza, puertas y antenas: ver esquemático del controlador.",
    ], alto=2.0)
    return l
