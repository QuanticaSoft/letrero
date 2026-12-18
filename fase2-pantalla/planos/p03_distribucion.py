"""P-03: numeración de módulos, cadenas de datos y alimentación por columna."""
import params as p
from calc.optica_consumo import calcular as calcular_optica
from planos.comun import PROYECTO, REVISION, Lamina, Vista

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
    v.etiqueta((x_ctrl, -H / 2 + 100), (x_ctrl + 150, -H / 2 - 120), f"Controlador: {p.CADENAS_DATOS} salidas de datos")
    v.etiqueta((centro_modulo(5, 3)[0] + 60, 0), (W / 2 + 60, 200), "Cadena de datos de la columna")
    v.etiqueta((centro_modulo(5, 0)[0] + 60, -AH / 2 + 30), (W / 2 + 60, -AH / 2 - 60),
               "Bus de 24 V de la columna (fusible F1-F6)")
    l.titulo_vista(ox, oy + H / 2 + 200, "VISTA FRONTAL (módulos numerados; datos en trazo naranja)")


def lamina() -> Lamina:
    l = Lamina("P-03", "Distribución de datos y energía", ESCALA, PROYECTO, REVISION)
    s = ESCALA
    o = calcular_optica()
    _frente(l, 120 * s, 200 * s)
    l.texto(250 * s, 274 * s, "COLUMNAS (un bus de 24 V y una cadena cada una)", 2.6)
    l.tabla(250, 271, ["Dato", "Valor"], [
        ["Columnas / módulos por columna", f"{p.MODULOS[0]} / {p.MODULOS[1]}"],
        ["Bits por cadena", f"{p.MODULOS[1] * p.MODULO_PX[0] * p.MODULO_PX[1] * p.CADENAS_POR_PIXEL}"],
        ["Potencia por columna al 100 %", f"{o['potencia_columna_w']:.0f} W"],
        ["Alimentación de la columna", f"24 V; buck a {p.TENSION_LED_V:g} V en cada módulo"],
        ["Corriente por columna al 100 %", f"{o['corriente_columna_24v_a']:.1f} A a 24 V"],
        ["Cable de potencia de la columna", "AWG 14 al módulo inferior; puente entre módulos"],
        ["Pantalla completa al 100 %", f"{o['potencia_pico_w']:.0f} W desde 24 V"],
        ["Mensaje típico, pleno sol", f"{o['perfil_potencia'][0][3]:.0f} W"],
        ["Energía diaria estimada", f"{o['energia_total_wh_dia'] / 1000:.2f} kWh"],
    ], [72, 75], alto_fila=4.5, alto_texto=1.9)
    l.notas(250 * s, 222 * s, [
        "DIRECCIÓN DE PÍXELES (para el firmware, Fase 5)",
        "Píxel (fila f, columna c), con la fila 0 arriba:",
        f"  columna de módulos C = c // {p.MODULO_PX[0]}",
        f"  módulo en la columna M = ({p.MATRIZ[1] - 1} - f) // {p.MODULO_PX[1]}   (M = 0 abajo)",
        f"  bit en la cadena = M * {p.MODULO_PX[0] * p.MODULO_PX[1] * p.CADENAS_POR_PIXEL} + índice dentro del módulo",
        "Se envía primero el bit del módulo de arriba (el más lejano).",
        "",
        "NOTAS",
        "1. El controlador va en el borde izquierdo y saca una cadena",
        "   por columna por el borde inferior. Si falla un módulo, solo",
        "   se apagan los de arriba de su columna.",
        "2. Rev. B: cada módulo lleva su buck de 24 a 6 V; el bus de",
        "   24 V entra al módulo inferior y sube de módulo en módulo.",
        "3. Caja de fusibles de 24 V bajo el controlador, un fusible",
        "   por columna (detalle y orden de bits: Fase 3).",
    ], alto=2.0)
    return l
