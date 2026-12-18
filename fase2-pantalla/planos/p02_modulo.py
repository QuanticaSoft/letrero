"""P-02: módulo P20 de diseño propio. Mecánica, óptica e interfaz; el esquemático y la PCB son de la Fase 3."""
import params as p
from calc.optica_consumo import calcular as calcular_optica
from planos.comun import PROYECTO, REVISION, Lamina, Vista

ESCALA = 2
MW, MH = p.MODULO_MM
LED_SEPARACION = 8  # entre los 2 LED de un píxel, en vertical
LED_OVALO = (4.2, 5.2)  # huella del LED ovalado de 5 mm visto de frente
AGUJEROS = p.AGUJEROS_MODULO
IDC = (20.3, 8.9)  # conector macho 2x10 de 2.54 mm con caja, medida exterior del 2x5
BORNERA = (10.2, 8.0)

PINES = [
    ("1", "CLK", "Reloj de desplazamiento"),
    ("2", "GND", ""),
    ("3", "DAT", "Datos serie (1 bit por píxel)"),
    ("4", "GND", ""),
    ("5", "LAT", "Carga los registros a las salidas"),
    ("6", "GND", ""),
    ("7", "OE/PWM", "Brillo global por PWM (activo bajo)"),
    ("8", "GND", ""),
    ("9", "FALLA", "Drenador abierto: LED abierto o sobretemperatura"),
    ("10", "GND", ""),
]


def _frente(l: Lamina, ox, oy):
    v = Vista(l, ox, oy)
    v.rect(-MW / 2, -MH / 2, MW, MH)
    for i in range(p.MODULO_PX[0]):
        for j in range(p.MODULO_PX[1]):
            cx = -MW / 2 + p.PASO / 2 + i * p.PASO
            cy = MH / 2 - p.PASO / 2 - j * p.PASO
            for dz in (-LED_SEPARACION / 2, LED_SEPARACION / 2):
                v.rect_centro(cx, cy + dz, *LED_OVALO, "DETALLE")
    for j in range(p.MODULO_PX[1]):
        y = MH / 2 - j * p.PASO - 1
        v.linea((-MW / 2 + 2, y), (MW / 2 - 2, y), "OCULTO")
    for c in AGUJEROS:
        v.circulo(c, 2.25)
    x0, y0 = -MW / 2 + p.PASO / 2, MH / 2 - p.PASO / 2
    v.cota_h((-MW / 2, MH / 2), (MW / 2, MH / 2), MH / 2 + 22)
    v.cota_h((x0, MH / 2), (x0 + p.PASO, MH / 2), MH / 2 + 10)
    v.cota_h((-MW / 2, -MH / 2), (x0, -MH / 2), -MH / 2 - 12)
    v.cota_h((-MW / 2, -MH / 2), (AGUJEROS[0][0], -MH / 2), -MH / 2 - 24)
    v.cota_v((MW / 2, -MH / 2), (MW / 2, MH / 2), MW / 2 + 22)
    v.cota_v((MW / 2, y0 - LED_SEPARACION / 2), (MW / 2, y0 + LED_SEPARACION / 2), MW / 2 + 10)
    v.cota_v((-MW / 2, AGUJEROS[1][1]), (-MW / 2, MH / 2), -MW / 2 - 12)
    v.etiqueta((x0, -MH / 2 + p.PASO / 2 + 4), (-100, -MH / 2 - 38), "2 LED ámbar por píxel")
    l.titulo_vista(ox, oy + MH / 2 + 45, f"VISTA FRONTAL — {p.MODULO_PX[0]}x{p.MODULO_PX[1]} px, P{p.PASO:g}")


def _dorso(l: Lamina, ox, oy):
    """Visto desde atrás. La entrada de datos queda abajo: las cadenas suben por la columna."""
    v = Vista(l, ox, oy)
    v.rect(-MW / 2, -MH / 2, MW, MH)
    v.rect(-MW / 2 + 8, -MH / 2 + 8, MW - 16, MH - 16, "DETALLE")
    for c in AGUJEROS:
        v.circulo(c, 2.25)
        v.circulo(c, 5, "DETALLE")
    v.rect_centro(0, -MH / 2 + 22, *IDC)
    v.rect_centro(0, MH / 2 - 22, *IDC)
    v.rect_centro(-70, 0, *BORNERA)
    v.rect_centro(70, 0, *BORNERA)
    for i in range(8):
        v.rect_centro(-105 + i * 30, 35 if i % 2 else -35, 10, 6, "OCULTO")
    v.etiqueta((0, -MH / 2 + 22), (60, -MH / 2 - 18), "ENTRADA DE DATOS (IDC 2x5)")
    v.etiqueta((0, MH / 2 - 22), (60, MH / 2 + 15), "SALIDA AL MÓDULO DE ARRIBA (IDC 2x5)")
    v.etiqueta((70, 0), (MW / 2 + 15, 25), "+24 V / GND (entrada y puente al módulo de arriba)")
    v.etiqueta((105, 35), (MW / 2 + 15, -25), "8 drivers de corriente constante de 16 canales")
    l.titulo_vista(ox, oy + MH / 2 + 45, "VISTA POSTERIOR")


def _corte(l: Lamina, ox, oy):
    """Corte vertical: la bandeja a la izquierda y los LED a la derecha."""
    v = Vista(l, ox, oy)
    capas = ["Bandeja trasera del módulo (drivers)", "PCB FR4", "LED ovalado de 5 mm", "Visera de la máscara"]
    bordes = [0.0]
    for nombre, espesor in p.APILADO:
        if nombre in capas:
            bordes.append(bordes[-1] + espesor)
    b_bandeja, b_pcb, b_led, b_visera = bordes[1:]
    v.rect(0, -MH / 2, b_bandeja, MH, "DETALLE")
    v.rect(b_bandeja, -MH / 2, b_pcb - b_bandeja, MH)
    for j in range(p.MODULO_PX[1]):
        zc = MH / 2 - p.PASO / 2 - j * p.PASO
        for dz in (-LED_SEPARACION / 2, LED_SEPARACION / 2):
            v.rect_centro((b_pcb + b_led) / 2, zc + dz, b_led - b_pcb, 3.4, "DETALLE")
        v.polilinea([(b_pcb, zc + p.PASO / 2 - 0.5), (b_visera, zc + p.PASO / 2 - 3)])
    for c in AGUJEROS[:2]:
        v.linea((-6, c[1]), (b_pcb, c[1]), "EJES")
    v.cota_h((0, MH / 2), (b_bandeja, MH / 2), MH / 2 + 8)
    v.cota_h((0, MH / 2), (b_visera, MH / 2), MH / 2 + 20, f"{b_visera:g}")
    v.cota_h((b_pcb, -MH / 2), (b_led, -MH / 2), -MH / 2 - 10)
    v.cota_h((b_led, -MH / 2), (b_visera, -MH / 2), -MH / 2 - 20)
    v.etiqueta((b_bandeja + 0.8, -50), (-35, -MH / 2 - 50), "PCB FR4 1.6 mm, máscara negra")
    v.etiqueta((b_visera - 2, -MH / 2 + 17), (b_visera - 20, -MH / 2 - 34), "Visera contra el sol")
    l.titulo_vista(ox + b_visera / 2, oy + MH / 2 + 45, "CORTE LATERAL")


def lamina() -> Lamina:
    l = Lamina("P-02", "Módulo LED P20", ESCALA, PROYECTO, REVISION)
    s = ESCALA
    o = calcular_optica()
    _frente(l, 115 * s, 205 * s)
    _dorso(l, 115 * s, 85 * s)
    _corte(l, 238 * s, 205 * s)
    l.texto(285 * s, 274 * s, "CARACTERÍSTICAS", 2.6)
    l.tabla(285, 271, ["Dato", "Valor"], [
        ["Píxeles / LED", f"{p.MODULO_PX[0] * p.MODULO_PX[1]} / {p.MODULO_PX[0] * p.MODULO_PX[1] * p.LEDS_POR_PIXEL}"],
        ["Color", f"Ámbar AlInGaP, {p.LED_LONGITUD_ONDA_NM} nm"],
        ["LED", "Cree C5SMF-AJS ovalado de 5 mm"],
        ["Intensidad por píxel", f"{o['intensidad_pixel_cd']:.1f} cd"],
        ["Corriente por LED", f"{o['corriente_led_ma']:.1f} mA (máx. {p.LED_CORRIENTE_NOMINAL_MA} mA)"],
        ["Alimentación", f"24 V CC; buck a {p.TENSION_LED_V:g} V en el módulo"],
        ["Consumo al 100 %", f"{o['corriente_modulo_a']:.2f} A / {o['potencia_modulo_w']:.1f} W"],
        ["Fijación", "4 tornillos M4 inox. a los rieles"],
        ["Protección", "Barniz conformal en las dos caras"],
        ["Masa", f"{p.MASA_MODULO_KG:g} kg"],
    ], [38, 82], alto_fila=4.3, alto_texto=1.9)
    l.texto(285 * s, 216 * s, "CONECTOR DE DATOS IDC 2x5 (2.54 mm)", 2.6)
    l.tabla(285, 213, ["Pin", "Señal", "Función"], [list(f) for f in PINES], [10, 18, 92],
            alto_fila=4.3, alto_texto=1.9)
    l.notas(285 * s, 158 * s, [
        "NOTAS",
        "1. Cada módulo es un registro de desplazamiento de 256 bits (128 con 2 LED):",
        "   el último bit de un módulo entra al siguiente de la columna.",
        "2. Cada módulo regenera CLK, LAT y OE con un buffer para que",
        "   la cadena de 7 módulos no degrade los flancos.",
        f"3. Por píxel, {p.CADENAS_POR_PIXEL} cadenas de {p.LEDS_POR_CADENA} LED en serie, cada una en un canal:",
        f"   {p.LEDS_POR_CADENA} x {p.LED_VF_MAX:g} V + {p.CAIDA_DRIVER_V:g} V del driver "
        f"= {o['tension_cadena_v']:.1f} V ≤ {p.TENSION_LED_V:g} V. El prototipo monta 1 cadena.",
        "4. Componentes, esquemático y PCB: Fase 3. Esta lámina",
        "   fija la mecánica y la interfaz que la Fase 3 debe cumplir.",
        "5. Medidas de conectores y drivers: indicativas.",
    ], alto=2.0)
    return l
