"""L-03 Lanza en A, acoplador de inercia y rueda jockey."""
from math import tan

import params as p
from planos import vistas
from planos.comun import PROYECTO, REVISION, NOTAS_SOLDADURA, tabla_despiece
from comun.lamina import Lamina

ESCALA = 15


def dibujar() -> Lamina:
    l = Lamina("L-03", "Lanza y enganche", ESCALA, PROYECTO, REVISION)
    s = ESCALA
    largo, angulo = vistas.geometria_lanza()
    yb = vistas.LANZA_Y_BASE
    w = p.CHASIS_ANCHO / 2

    # --- PLANTA ---
    x_ini = p.CHASIS_X_DEL - 500
    ox, oy = 35 * s - x_ini, 200 * s
    t = lambda x, y: (ox + x, oy + y)  # noqa: E731
    for sy in (-1, 1):
        y0 = w - p.LARGUERO.ancho if sy > 0 else -w
        l.rect(*t(x_ini, y0), p.CHASIS_X_DEL - x_ini, p.LARGUERO.ancho, "DETALLE")
        pts = vistas.poligono_tubo((p.CHASIS_X_DEL, sy * yb), (p.LANZA_X_APICE, 0), p.LANZA.ancho)
        l.polilinea([t(*q) for q in pts], True)
        # Cartelas en la unión con el chasis
        l.polilinea([t(p.CHASIS_X_DEL, sy * (yb - 40 - 150)), t(p.CHASIS_X_DEL, sy * (yb - 40)),
                     t(p.CHASIS_X_DEL + 150, sy * (yb - 40 - 150 * tan(vistas.angulo_lanza_rad())))], True,
                    "DETALLE")
        # Anclajes de cadenas de seguridad
        xc = p.LANZA_X_APICE - 350
        yc = sy * yb * (p.LANZA_X_APICE - xc) / (p.LANZA_X_APICE - p.CHASIS_X_DEL)
        l.circulo(t(xc, yc - sy * 60), 15, "DETALLE")
    l.rect_centro(*t(p.CHASIS_X_DEL - p.TRAVESANO.ancho / 2, 0), p.TRAVESANO.ancho, p.CHASIS_ANCHO - 100, "DETALLE")
    l.rect(*t(p.LANZA_X_APICE - 200, -100), 250, 200)  # plancha del ápice
    l.rect(*t(p.LANZA_X_APICE - 150, -45), p.ENGANCHE_LARGO + 180, 90, "MOVIL")  # acoplador comprado
    l.circulo(t(p.X_ENGANCHE, 0), 25.4)
    for dx in (-130, -40):
        l.circulo(t(p.LANZA_X_APICE + dx, 0), 9)
    yj = yb * (p.LANZA_X_APICE - p.X_RUEDA_JOCKEY) / (p.LANZA_X_APICE - p.CHASIS_X_DEL)
    l.circulo(t(p.X_RUEDA_JOCKEY, yj + 90), 40, "MOVIL")
    l.eje(t(x_ini - 100, 0), t(p.X_ENGANCHE + 200, 0))
    l.titulo_vista(ox + (x_ini + p.X_ENGANCHE) / 2, oy + w + 900, "PLANTA DE LA LANZA")

    l.cota_h(t(p.CHASIS_X_DEL, w), t(p.LANZA_X_APICE, w), oy + w + 200)
    l.cota_h(t(p.LANZA_X_APICE, w), t(p.X_ENGANCHE, w), oy + w + 200)
    l.cota_h(t(p.CHASIS_X_DEL, -w), t(p.X_RUEDA_JOCKEY, -w), oy - w - 250, f"{p.X_RUEDA_JOCKEY - p.CHASIS_X_DEL:.0f} (JOCKEY)")
    l.cota_v(t(p.CHASIS_X_DEL - 150, yb), t(p.CHASIS_X_DEL - 150, -yb), ox + x_ini - 200, f"{2 * yb:.0f} (EJES)")
    l.cota_alineada(t(p.CHASIS_X_DEL, -yb), t(p.LANZA_X_APICE, 0), 250, f"{largo:.0f} (EJE DEL TUBO)")
    l.etiqueta(t(p.X_ENGANCHE, 0), t(p.X_ENGANCHE + 150, -350), "BOLA 2\" — ACOPLADOR DE INERCIA (CO-04)")
    l.etiqueta(t(p.X_RUEDA_JOCKEY, yj + 90), t(p.X_RUEDA_JOCKEY - 200, w + 350), "RUEDA JOCKEY (CO-05)")
    l.etiqueta(t(p.LANZA_X_APICE - 350, -yb * 350 / (p.LANZA_X_APICE - p.CHASIS_X_DEL) + 60),
               t(p.LANZA_X_APICE - 100, -w - 250), "ANCLAJE DE CADENA (CO-10)")

    # --- VISTA LATERAL ---
    oz = 95 * s
    tz = lambda x, z: (ox + x, oz + z)  # noqa: E731
    l.linea(tz(x_ini, 0), tz(p.X_ENGANCHE + 200, 0), "DETALLE")
    l.rect(*tz(x_ini, p.Z_CHASIS_INF), p.CHASIS_X_DEL - x_ini, p.LARGUERO.alto, "DETALLE")
    l.rect(*tz(p.CHASIS_X_DEL, p.Z_CHASIS_INF), p.LANZA_X_APICE - p.CHASIS_X_DEL, p.LANZA.alto)
    l.rect(*tz(p.LANZA_X_APICE - 200, p.Z_CHASIS_INF + p.LANZA.alto), 250, 8)
    l.rect(*tz(p.LANZA_X_APICE - 200, p.Z_CHASIS_INF - 8), 250, 8)
    l.rect(*tz(p.LANZA_X_APICE - 150, p.Z_ENGANCHE - 30), p.ENGANCHE_LARGO + 180, 110, "MOVIL")
    l.circulo(tz(p.X_ENGANCHE, p.Z_ENGANCHE), 25.4)
    l.rect(*tz(p.X_RUEDA_JOCKEY - 30, 200), 60, 650, "MOVIL")
    l.circulo(tz(p.X_RUEDA_JOCKEY, 100), 100, "MOVIL")
    l.cota_v(tz(p.X_ENGANCHE, p.Z_ENGANCHE), tz(p.X_ENGANCHE, 0), ox + p.X_ENGANCHE + 300)
    l.cota_v(tz(p.LANZA_X_APICE, p.Z_CHASIS_INF + p.LANZA.alto), tz(p.LANZA_X_APICE, p.Z_CHASIS_INF),
             ox + p.LANZA_X_APICE - 350)
    l.titulo_vista(ox + (x_ini + p.X_ENGANCHE) / 2, oz - 350, "VISTA LATERAL")

    # --- DETALLE DE CORTES ---
    l.notas(35 * s, 52 * s, [
        "CORTES DE LOS BRAZOS LA-01 (usar el DXF 1:1 como plantilla):",
        f"• Extremo trasero: a tope contra el travesaño delantero; corte a {90 - angulo:.1f}° respecto del eje del tubo.",
        f"• Extremo delantero (ápice): corte a {angulo:.1f}° respecto del eje del tubo, sobre la línea central.",
        f"• Ángulo de cada brazo respecto de la línea central: {angulo:.1f}°.",
        "• Cartelas LA-03 de 6 mm (arriba y abajo) en cada unión lanza-chasis.",
        "• Planchas LA-02 de 8 mm arriba y abajo del ápice; taladrar según el acoplador comprado.",
    ], alto=2.0)

    y = tabla_despiece(l, 230, 282, "L-03")
    l.notas(232 * s, (y - 6) * s, ["NOTAS:", *NOTAS_SOLDADURA,
                                   "Acoplador de inercia (CO-04): pernos grado 8 según el fabricante.",
                                   "Cable de ruptura (breakaway) unido al vehículo tractor.",
                                   f"Altura de la bola nivelada: {p.Z_ENGANCHE} mm ± 50 mm."], alto=1.9)
    return l
