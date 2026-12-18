"""L-07 Estabilizadores telescópicos, iluminación y conector eléctrico."""
import params as p
from planos.comun import PROYECTO, REVISION, NOTAS_SOLDADURA, tabla_despiece
from comun.lamina import Lamina

ESCALA = 10
D_AGUJERO = p.PASADOR_DIAM + 1
DIST_AGUJERO_CAMISA = 40  # del extremo abierto de la camisa
PLACA_GATO = (150, 150, 8)

# Conector redondo de 7 pines ISO 1724 (12 V), el estándar europeo más común en Bolivia
PINES_ISO_1724 = [
    ("1", "L", "Giro izquierdo", "Amarillo"),
    ("2", "54G", "Niebla trasera / auxiliar", "Azul"),
    ("3", "31", "Masa", "Blanco"),
    ("4", "R", "Giro derecho", "Verde"),
    ("5", "58R", "Posición derecha y placa", "Marrón"),
    ("6", "54", "Freno (stop)", "Rojo"),
    ("7", "58L", "Posición izquierda", "Negro"),
]


def agujeros_brazo() -> dict[str, float]:
    """Distancia de cada agujero del pasador al extremo exterior del brazo."""
    return {
        "Recogido": DIST_AGUJERO_CAMISA,
        "Extendido": DIST_AGUJERO_CAMISA + p.ESTAB_EXTENSION_MAX,
    }


def _camisa(l: Lamina, ox: float, oy: float):
    c = p.CAMISA_ESTAB
    l.rect(ox, oy, p.CHASIS_ANCHO, c.alto)
    l.linea((ox, oy + c.espesor), (ox + p.CHASIS_ANCHO, oy + c.espesor), "OCULTO")
    l.linea((ox, oy + c.alto - c.espesor), (ox + p.CHASIS_ANCHO, oy + c.alto - c.espesor), "OCULTO")
    xa = ox + p.CHASIS_ANCHO - DIST_AGUJERO_CAMISA
    l.circulo((xa, oy + c.alto / 2), D_AGUJERO / 2)
    l.cruz_centro((xa, oy + c.alto / 2), D_AGUJERO / 2)
    for xl in (ox + p.LARGUERO.ancho / 2, ox + p.CHASIS_ANCHO - p.LARGUERO.ancho / 2):
        l.rect_centro(xl, oy + c.alto + p.LARGUERO.alto / 2, p.LARGUERO.ancho, p.LARGUERO.alto, "DETALLE")
    l.cota_h((ox, oy), (ox + p.CHASIS_ANCHO, oy), oy - 120)
    l.cota_h((xa, oy + c.alto), (ox + p.CHASIS_ANCHO, oy + c.alto), oy + c.alto + 200)
    l.texto(ox + 30, oy + c.alto + 150, "LARGUEROS (soldar arriba)", 1.8)
    l.titulo_vista(ox + p.CHASIS_ANCHO / 2, oy + c.alto + 380, f"CH-05 CAMISA {c.nombre} (x4)")


def _brazo(l: Lamina, ox: float, oy: float):
    b = p.BRAZO_ESTAB
    largo = p.BRAZO_ESTAB_LARGO
    l.rect(ox, oy, largo, b.alto)
    pe, _, e = PLACA_GATO
    l.rect(ox + largo, oy + b.alto / 2 - pe / 2, e, pe)
    l.rect(ox + largo + e, oy + b.alto / 2 - 25, p.ESTAB_OFFSET_GATO * 2 - e, 50, "MOVIL")
    for i, (nombre, d) in enumerate(agujeros_brazo().items()):
        xa = ox + largo - d
        l.circulo((xa, oy + b.alto / 2), D_AGUJERO / 2)
        l.cruz_centro((xa, oy + b.alto / 2), D_AGUJERO / 2)
        l.cota_h((xa, oy + b.alto), (ox + largo, oy + b.alto), oy + b.alto + 150 + i * 150, f"{d:.0f} ({nombre})")
    l.circulo((ox + 30, oy + b.alto / 2), 5.5)
    l.cota_h((ox, oy), (ox + largo, oy), oy - 120)
    l.etiqueta((ox + 30, oy + b.alto / 2), (ox + 250, oy - 250), "TOPE: PERNO M10 (evita que el brazo salga)")
    l.etiqueta((ox + largo + e, oy + b.alto / 2 + pe / 2 - 10), (ox + largo + 150, oy + 300),
               f"PLACA {pe}x{pe}x{e} + GATO CO-06")
    l.titulo_vista(ox + largo / 2, oy - 380, f"CH-06 BRAZO {b.nombre} (x4)")


def _luces(l: Lamina, ox: float, oy: float):
    """Vista posterior del travesaño trasero con las luces."""
    w = p.CHASIS_ANCHO
    l.rect(ox - w / 2, oy, w, p.LARGUERO.alto)
    for sx in (-1, 1):
        cx = ox + sx * (w / 2 - 150)
        l.rect_centro(cx, oy - 80, 200, 90, "MOVIL")
        l.rect(cx - 100, oy - 35, 200, 35, "DETALLE")
        l.texto(cx, oy - 90, "STOP/GIRO/POS.", 1.6, "CENTER")
        l.circulo((ox + sx * (w / 2 - 350), oy + 50), 30, "MOVIL")
    l.rect_centro(ox, oy - 80, 520, 110, "DETALLE")
    l.texto(ox, oy - 90, "PLACA + LUZ DE PLACA", 1.6, "CENTER")
    l.cota_h((ox - w / 2 + 150, oy), (ox + w / 2 - 150, oy), oy + 250)
    l.titulo_vista(ox, oy + 450, "ILUMINACIÓN TRASERA (vista posterior)")
    l.notas(ox - w / 2, oy - 220, [
        "Círculos: catadióptricos rojos Ø60. Cinta reflectiva clase 2 (roja/blanca)",
        "en los costados y la parte trasera del chasis y en los bordes de la pantalla.",
        "Luces de posición laterales ámbar sobre los guardabarros.",
    ], alto=1.8)


def dibujar() -> Lamina:
    l = Lamina("L-07", "Estabilizadores, luces y conexión", ESCALA, PROYECTO, REVISION)
    s = ESCALA
    _camisa(l, 35 * s, 225 * s)
    _brazo(l, 35 * s, 160 * s)
    _luces(l, 105 * s, 65 * s)

    y = l.tabla(232, 282, ["PIN", "BORNE", "FUNCIÓN", "COLOR"], [list(f) for f in PINES_ISO_1724],
                [10, 14, 50, 22], alto_fila=4.2, alto_texto=1.9)
    l.texto(232 * s, (y - 4) * s, "CONECTOR ISO 1724, 7 PINES, 12 V (verificar en el vehículo tractor)", 1.9)
    extras = [["CO-06", "Gato estabilizador giratorio 1000 lb", "comprado", "—", "4", f"{4 * 6.5:.1f}"],
              ["CO-09", "Juego de luces LED y conector de 7 pines", "comprado", "—", "1", "3.0"]]
    y = tabla_despiece(l, 230, y - 10, "L-07", extras)
    l.notas(232 * s, (y - 5) * s, [
        "NOTAS:",
        f"1. Pasadores Ø{p.PASADOR_DIAM} con chaveta R y cadena de retención soldada.",
        f"2. Extensión de trabajo: {p.ESTAB_EXTENSION_MAX} mm; ancho entre gatos: {2 * p.Y_GATO_DESPLEGADO:.0f} mm.",
        "3. Bajo los gatos usar tacos de madera de 300x300 en terreno blando.",
        "4. Cableado en conducto corrugado de 3/4\" sujeto a los largueros cada 400 mm.",
        "5. El freno de inercia es mecánico: no necesita conexión eléctrica.",
        *NOTAS_SOLDADURA[:2],
    ], alto=1.9)
    return l
