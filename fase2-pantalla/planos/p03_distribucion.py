"""P-03: numeración de módulos, cadenas de datos y alimentación por columna."""
import params as p
from calc.optica_consumo import calcular as calcular_optica
from planos.comun import PROYECTO, Lamina, Vista

ESCALA = 15
W, H = p.GABINETE_ANCHO, p.GABINETE_ALTO
AW, AH = p.AREA_ACTIVA
MW, MH = p.MODULO_MM


def centro_modulo(columna: int, fila_desde_abajo: int) -> tuple[float, float]:
    return -AW / 2 + (columna + 0.5) * MW, -AH / 2 + (fila_desde_abajo + 0.5) * MH


def _frente(l: Lamina, ox, oy):
    v = Vista(l, ox, oy)
    v.rect(-W / 2, -H / 2, W, H)
    x_ctrl = -W / 2 + 70
    v.rect_centro(x_ctrl, -H / 2 + 230, 110, 300, "DETALLE")
    v.texto(x_ctrl, -H / 2 + 400, "CTRL", 2.0, "CENTER")
    y_bus = -H / 2 + 40
    v.polilinea([(x_ctrl, -H / 2 + 80), (x_ctrl, y_bus), (centro_modulo(p.MODULOS[0] - 1, 0)[0], y_bus)], capa="MOVIL")
    for c in range(p.MODULOS[0]):
        for f in range(p.MODULOS[1]):
            cx, cy = centro_modulo(c, f)
            v.rect_centro(cx, cy, MW - 8, MH - 8, "DETALLE")
            v.texto(cx - 140, cy - 62, f"C{c + 1}-M{f + 1}", 1.9)
        x = centro_modulo(c, 0)[0] + 60
        v.polilinea([(x - 60, y_bus), (x, -AH / 2 + 30), (x, AH / 2 - 60)], capa="MOVIL")
        v.polilinea([(x - 20, AH / 2 - 100), (x, AH / 2 - 60), (x + 20, AH / 2 - 100)], capa="MOVIL")
        xf = centro_modulo(c, 0)[0] - 60
        v.rect_centro(xf, AH / 2 - MH * 1.5 + 20, 97 / 2, 159 / 2, "OCULTO")
        v.texto(xf + 30, AH / 2 - MH * 1.5 + 10, f"F{c + 1}", 1.9)
    v.etiqueta((x_ctrl, -H / 2 + 100), (x_ctrl + 150, -H / 2 - 120), f"Controlador: {p.CADENAS_DATOS} salidas de datos")
    v.etiqueta((centro_modulo(5, 3)[0] + 60, 0), (W / 2 + 60, 200), "Cadena de datos de la columna")
    v.etiqueta((centro_modulo(5, 0)[0] - 60, AH / 2 - MH * 1.5), (W / 2 + 60, AH / 2 + 60), "Fuente de la columna")
    l.titulo_vista(ox, oy + H / 2 + 200, "VISTA FRONTAL (módulos numerados; datos en trazo naranja)")


def lamina() -> Lamina:
    l = Lamina("P-03", "Distribución de datos y energía", ESCALA, PROYECTO)
    s = ESCALA
    o = calcular_optica()
    _frente(l, 120 * s, 200 * s)
    l.texto(250 * s, 274 * s, "COLUMNAS (una fuente y una cadena cada una)", 2.6)
    l.tabla(250, 271, ["Dato", "Valor"], [
        ["Columnas / módulos por columna", f"{p.MODULOS[0]} / {p.MODULOS[1]}"],
        ["Bits por cadena", f"{p.MODULOS[1] * p.MODULO_PX[0] * p.MODULO_PX[1]}"],
        ["Potencia por columna al 100 %", f"{o['potencia_columna_w']:.0f} W"],
        ["Fuente por columna", f"{p.POTENCIA_FUENTE_W} W, 24 V → {p.TENSION_LED_V:g} V"],
        ["Corriente por columna al 100 %", f"{p.MODULOS[1] * o['corriente_modulo_a']:.1f} A"],
        ["Cable de potencia a cada módulo", "1.5 mm², en estrella desde la fuente"],
        ["Pantalla completa al 100 %", f"{o['potencia_pico_w']:.0f} W desde 24 V"],
        ["Mensaje típico, pleno sol", f"{o['perfil_potencia'][0][3]:.0f} W"],
        ["Energía diaria estimada", f"{o['energia_total_wh_dia'] / 1000:.2f} kWh"],
    ], [72, 75], alto_fila=4.5, alto_texto=1.9)
    l.notas(250 * s, 222 * s, [
        "DIRECCIÓN DE PÍXELES (para el firmware, Fase 5)",
        "Píxel (fila f, columna c), con la fila 0 arriba:",
        f"  columna de módulos C = c // {p.MODULO_PX[0]}",
        f"  módulo en la columna M = ({p.MATRIZ[1] - 1} - f) // {p.MODULO_PX[1]}   (M = 0 abajo)",
        f"  bit en la cadena = M * {p.MODULO_PX[0] * p.MODULO_PX[1]} + índice dentro del módulo",
        "Se envía primero el bit del módulo de arriba (el más lejano).",
        "",
        "NOTAS",
        "1. El controlador va en el borde izquierdo y saca una cadena",
        "   por columna por el borde inferior. Si falla un módulo, solo",
        "   se apagan los de arriba de su columna.",
        "2. Fuente montada en la chapa trasera detrás de la fila 2",
        "   de su columna; acceso desmontando ese módulo.",
        "3. Distribución de 24 V a las fuentes con fusible por fuente",
        "   en el tablero del controlador (detalle en la Fase 3).",
    ], alto=2.0)
    return l
