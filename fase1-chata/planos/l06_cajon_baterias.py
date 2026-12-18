"""L-06 Cajón de baterías y electrónica: desarrollo de chapa para corte CNC y plegado."""
from pathlib import Path

import ezdxf

import params as p
from planos.comun import PROYECTO, REVISION, tabla_despiece
from comun.lamina import Lamina

ESCALA = 10
PESTANA = 20  # pestañas de esquina para remachar o soldar
FALDON_TAPA = 30
HOLGURA_TAPA = 3
RANURAS_VENTILACION = 4
PRENSAESTOPAS_DIAM = 29  # PG21


def dimensiones():
    largo = p.CAJON_X[1] - p.CAJON_X[0]
    return largo, p.CAJON_ANCHO, p.CAJON_ALTO


def dibujar_desarrollo_cuerpo(h, ox: float, oy: float):
    """`h` debe tener los métodos polilinea, linea y circulo (Lamina u HojaCNC)."""
    lx, ly, alto = dimensiones()  # lx: a lo largo del remolque, ly: a lo ancho
    # Contorno en cruz: la base al centro, las 4 caras alrededor y pestañas en las caras largas
    x0, x1, y0, y1 = ox, ox + ly, oy, oy + lx
    pts = [
        (x0, y0 - alto), (x1, y0 - alto),
        (x1 + PESTANA, y0 - alto + 5), (x1 + PESTANA, y0 - 5), (x1, y0),
        (x1 + alto, y0), (x1 + alto, y1), (x1, y1),
        (x1 + PESTANA, y1 + 5), (x1 + PESTANA, y1 + alto - 5), (x1, y1 + alto),
        (x0, y1 + alto),
        (x0 - PESTANA, y1 + alto - 5), (x0 - PESTANA, y1 + 5), (x0, y1),
        (x0 - alto, y1), (x0 - alto, y0), (x0, y0),
        (x0 - PESTANA, y0 - 5), (x0 - PESTANA, y0 - alto + 5),
    ]
    h.polilinea(pts, True, "CORTE_CNC")
    for a, b in (((x0, y0), (x1, y0)), ((x0, y1), (x1, y1)), ((x0, y0), (x0, y1)), ((x1, y0), (x1, y1)),
                 ((x0, y0 - alto), (x0, y0)), ((x1, y0 - alto), (x1, y0)),
                 ((x0, y1), (x0, y1 + alto)), ((x1, y1), (x1, y1 + alto))):
        h.linea(a, b, "PLIEGUE")
    # Ranuras de ventilación en las caras cortas (laterales del remolque)
    for xc in (x0 - alto / 2, x1 + alto / 2):
        for i in range(RANURAS_VENTILACION):
            yc = y0 + lx / 2 + (i - (RANURAS_VENTILACION - 1) / 2) * 60
            h.polilinea([(xc - 75, yc - 6), (xc + 75, yc - 6), (xc + 75, yc + 6), (xc - 75, yc + 6)], True,
                        "CORTE_CNC")
    # Prensaestopas en la cara trasera (hacia el mástil)
    for dx in (-150, 150):
        h.circulo((ox + ly / 2 + dx, y0 - alto / 2), PRENSAESTOPAS_DIAM / 2, "CORTE_CNC")
    # Agujeros de fijación a los rieles en la base
    for xb in (x0 + 25 + 25, x1 - 50):
        for yb in (y0 + 80, y1 - 80):
            h.circulo((xb, yb), 5.5, "CORTE_CNC")


def dibujar_desarrollo_tapa(h, ox: float, oy: float):
    lx, ly, _ = dimensiones()
    a, b = ly + 2 * (p.CAJON_CHAPA + HOLGURA_TAPA), lx + 2 * (p.CAJON_CHAPA + HOLGURA_TAPA)
    f = FALDON_TAPA
    pts = [(ox, oy - f), (ox + a, oy - f), (ox + a, oy), (ox + a + f, oy), (ox + a + f, oy + b),
           (ox + a, oy + b), (ox + a, oy + b + f), (ox, oy + b + f), (ox, oy + b), (ox - f, oy + b),
           (ox - f, oy), (ox, oy)]
    h.polilinea(pts, True, "CORTE_CNC")
    for p1, p2 in (((ox, oy), (ox + a, oy)), ((ox, oy + b), (ox + a, oy + b)),
                   ((ox, oy), (ox, oy + b)), ((ox + a, oy), (ox + a, oy + b))):
        h.linea(p1, p2, "PLIEGUE")
    return a, b


class HojaCNC:
    """DXF limpio, 1:1, solo con las capas de corte y de pliegue."""

    def __init__(self):
        self.doc = ezdxf.new("R2010")
        self.doc.units = ezdxf.units.MM
        self.doc.layers.add("CORTE_CNC", color=1)
        self.doc.layers.add("PLIEGUE", color=3, linetype="DASHED")
        self.msp = self.doc.modelspace()

    def polilinea(self, pts, cerrada=False, capa="CORTE_CNC"):
        self.msp.add_lwpolyline(pts, close=cerrada, dxfattribs={"layer": capa})

    def linea(self, a, b, capa="CORTE_CNC"):
        self.msp.add_line(a, b, dxfattribs={"layer": capa})

    def circulo(self, c, r, capa="CORTE_CNC"):
        self.msp.add_circle(c, r, dxfattribs={"layer": capa})


def exportar_cnc(carpeta: Path) -> list[Path]:
    salidas = []
    for nombre, funcion in (("cuerpo", dibujar_desarrollo_cuerpo), ("tapa", dibujar_desarrollo_tapa)):
        hoja = HojaCNC()
        funcion(hoja, 0, 0)
        ruta = carpeta / f"CNC_cajon_{nombre}_chapa{p.CAJON_CHAPA:g}mm.dxf"
        hoja.doc.saveas(ruta)
        salidas.append(ruta)
    return salidas


def dibujar() -> Lamina:
    l = Lamina("L-06", "Cajón de baterías (desarrollo CNC)", ESCALA, PROYECTO, REVISION)
    s = ESCALA
    lx, ly, alto = dimensiones()
    ox, oy = 62 * s, 100 * s
    dibujar_desarrollo_cuerpo(l, ox, oy)
    l.cota_h((ox, oy + lx), (ox + ly, oy + lx), oy + lx + alto + 120)
    l.cota_v((ox + ly, oy + lx), (ox + ly, oy), ox + ly + alto + 120)
    l.cota_h((ox - alto, oy), (ox, oy), oy - alto - 120)
    l.cota_v((ox, oy), (ox, oy - alto), ox - alto - 150)
    l.texto(ox + ly / 2, oy + lx / 2, "BASE", 3, "MIDDLE")
    l.texto(ox + ly / 2, oy - alto / 2 + 50, "CARA TRASERA (HACIA EL MÁSTIL): 2 PRENSAESTOPAS PG21", 1.8, "CENTER")
    l.texto(ox - alto / 2, oy + lx / 2 + 160, "VENTILACIÓN", 1.8, "CENTER")
    l.titulo_vista(ox + ly / 2, oy + lx + alto + 330, "DESARROLLO DEL CUERPO CB-01 (cotas exteriores)")

    ox2, oy2 = 222 * s, 72 * s
    a, b = dibujar_desarrollo_tapa(l, ox2, oy2)
    l.cota_h((ox2, oy2 + b), (ox2 + a, oy2 + b), oy2 + b + FALDON_TAPA + 100)
    l.cota_v((ox2 + a, oy2 + b), (ox2 + a, oy2), ox2 + a + FALDON_TAPA + 100)
    l.texto(ox2 + a / 2, oy2 + b / 2, "TAPA CB-02", 3, "MIDDLE")
    l.titulo_vista(ox2 + a / 2, oy2 + b + FALDON_TAPA + 300, f"DESARROLLO DE LA TAPA (faldón {FALDON_TAPA} mm)")

    y = tabla_despiece(l, 230, 282, "L-06")
    l.notas(232 * s, (y - 5) * s, [
        "NOTAS:",
        f"1. Chapa galvanizada de {p.CAJON_CHAPA:g} mm, corte láser o plasma CNC. Usar los archivos",
        "   CNC_cajon_*.dxf (capa CORTE_CNC = corte, PLIEGUE = doblez a 90°).",
        "2. Las cotas son exteriores. Ajustar el desarrollo con la deducción de pliegue de",
        f"   la plegadora (≈ 1.75 x espesor por doblez con radio interior = espesor).",
        "3. Pestañas de esquina: remachar (remache pop de 3/16\") y sellar con poliuretano.",
        "4. Tapa con bisagra de piano en el lado delantero, burlete EPDM y portacandado.",
        "   La tapa se abre solo con la pantalla elevada (en transporte queda debajo).",
        "5. Ventilación: rejillas con malla anti-insectos por dentro. Con LiFePO4 no hay",
        "   desprendimiento de gases; si se usa AGM, añadir una ventilación alta.",
        "6. Baterías: 4 x 12 V 200 Ah (522x238x218) en disposición 2x2, sobre goma de",
        "   10 mm y sujetas con cinchas. Capacidad final: Fase 4.",
        "7. Pintura en polvo amarilla RAL 1023 sobre el galvanizado.",
    ], alto=1.9)
    return l
