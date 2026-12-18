"""L-05 Bastidor de la pantalla y soporte giratorio e inclinable del arreglo solar."""
from math import cos, hypot, radians, sin

import params as p
from planos.comun import NOTAS_SOLDADURA, tabla_despiece
from planos.lamina import Lamina

ESCALA = 20
ANGULOS_PANEL = (0, 15, 25, 35)
PUNTAL_BRAZO = 600  # de la bisagra al anclaje del puntal en el marco
PUNTAL_BAJO_BISAGRA = 100  # anclaje inferior del puntal en el collarín
PERNOS_POSTE = 4  # pernos M10 por poste hacia el gabinete


def largo_puntal(angulo_grados: float) -> float:
    a = radians(angulo_grados)
    return hypot(PUNTAL_BRAZO * cos(a), PUNTAL_BRAZO * sin(a) + PUNTAL_BAJO_BISAGRA)


def _bastidor_frontal(l: Lamina, ox: float, oz: float):
    """Bastidor visto desde atrás de la pantalla. z=0 en el borde inferior de la pantalla."""
    t = lambda x, z: (ox + x, oz + z)  # noqa: E731
    tope = p.PANTALLA_ALTO + p.TOPE_MASTIL_SOBRE_PANTALLA
    largo_viga = p.PANTALLA_ANCHO - 200
    b = p.BASTIDOR
    l.rect(*t(-p.PANTALLA_ANCHO / 2, 0), p.PANTALLA_ANCHO, p.PANTALLA_ALTO, "OCULTO")
    l.rect(*t(-largo_viga / 2, tope - b.alto), largo_viga, b.alto)
    largo_poste = p.PANTALLA_ALTO - 100
    for sx in (-1, 1):
        xp = sx * p.BASTIDOR_SEP_POSTES / 2
        l.rect(*t(xp - b.alto / 2, tope - b.alto - largo_poste), b.alto, largo_poste)
        for i in range(PERNOS_POSTE):
            zb = tope - b.alto - 150 - i * (largo_poste - 250) / (PERNOS_POSTE - 1)
            l.circulo(t(xp, zb), 5.5)
    for xb in (-largo_viga / 2 + 100, largo_viga / 2 - 100):
        l.circulo(t(xb, tope - b.alto / 2), 5.5)
    for xb in (-80, 80):
        l.circulo(t(xb, tope - b.alto / 2), 6.5, "MOVIL")
    l.rect_centro(*t(0, tope + 6), 260, 12, "MOVIL")
    l.rect(*t(-p.MASTIL_INT.ancho / 2, tope - 900), p.MASTIL_INT.ancho, 900, "OCULTO")
    l.eje(t(0, -100), t(0, tope + 200))
    l.cota_h(t(-largo_viga / 2, tope), t(largo_viga / 2, tope), oz + tope + 200)
    l.cota_h(t(-p.PANTALLA_ANCHO / 2, 0), t(p.PANTALLA_ANCHO / 2, 0), oz - 200)
    l.cota_h(t(-p.BASTIDOR_SEP_POSTES / 2, 0), t(p.BASTIDOR_SEP_POSTES / 2, 0), oz - 400,
             f"{p.BASTIDOR_SEP_POSTES} (EJES DE POSTES)")
    l.cota_v(t(-p.PANTALLA_ANCHO / 2, p.PANTALLA_ALTO), t(-p.PANTALLA_ANCHO / 2, 0), ox - p.PANTALLA_ANCHO / 2 - 200)
    l.cota_v(t(p.BASTIDOR_SEP_POSTES / 2, tope - b.alto), t(p.BASTIDOR_SEP_POSTES / 2, tope - b.alto - largo_poste),
             ox + p.PANTALLA_ANCHO / 2 + 200)
    l.titulo_vista(ox, oz + tope + 500, "BASTIDOR, VISTO DESDE ATRÁS (pantalla en línea oculta)")


def _corte_lateral(l: Lamina, ox: float, oz: float):
    """Corte lateral: la horizontal es Y (la pantalla a la derecha). z=0 en el borde inferior de la pantalla."""
    t = lambda y, z: (ox + y, oz + z)  # noqa: E731
    tope = p.PANTALLA_ALTO + p.TOPE_MASTIL_SOBRE_PANTALLA
    l.rect(*t(-p.MASTIL_INT.ancho / 2, tope - 1000), p.MASTIL_INT.ancho, 1000)
    l.rect(*t(-p.MASTIL_EXT.ancho / 2, -300), p.MASTIL_EXT.ancho, tope - 1100, "DETALLE")
    l.rect(*t(-70, tope), 300, 12)
    yv = p.Y_DORSO_PANTALLA - p.BASTIDOR.ancho
    l.rect(*t(yv, tope - p.BASTIDOR.alto), p.BASTIDOR.ancho, p.BASTIDOR.alto)
    l.rect(*t(yv, tope - p.BASTIDOR.alto - (p.PANTALLA_ALTO - 100)), p.BASTIDOR.ancho, p.PANTALLA_ALTO - 100)
    l.rect(*t(p.Y_DORSO_PANTALLA, 0), p.PANTALLA_PROF, p.PANTALLA_ALTO, "MOVIL")
    l.rect(*t(-30, tope + 12), 60, p.SOLAR_ALTURA_SOBRE_TOPE - 32, "DETALLE")
    l.eje(t(0, tope - 1100), t(0, tope + 300))
    l.cota_h(t(0, 0), t(p.Y_DORSO_PANTALLA, 0), oz - 200, f"{p.Y_DORSO_PANTALLA:.0f}")
    l.cota_h(t(p.Y_DORSO_PANTALLA, 0), t(p.Y_DORSO_PANTALLA + p.PANTALLA_PROF, 0), oz - 200)
    l.cota_v(t(p.Y_DORSO_PANTALLA + p.PANTALLA_PROF, tope), t(p.Y_DORSO_PANTALLA + p.PANTALLA_PROF, p.PANTALLA_ALTO),
             ox + p.Y_DORSO_PANTALLA + p.PANTALLA_PROF + 150)
    l.titulo_vista(ox + 50, oz + tope + 500, "CORTE LATERAL")


def _arreglo_solar(l: Lamina, cx: float, cy: float):
    w, lg = p.SOLAR_ARREGLO_ANCHO, p.SOLAR_ARREGLO_LARGO
    m = p.SOLAR_MARCO.ancho
    l.rect_centro(cx, cy, w, lg)
    l.rect_centro(cx, cy, w - 2 * m, lg - 2 * m, "DETALLE")
    for sx in (-1, 1):
        l.rect_centro(cx + sx * w / 4, cy, m, lg - 2 * m)
        l.rect_centro(cx + sx * w / 4, cy, p.PANEL_SOLAR_DIM[1] - 10, p.PANEL_SOLAR_DIM[0] - 10, "MOVIL")
    l.linea((cx - w / 2 - 100, cy), (cx + w / 2 + 100, cy), "EJES")
    l.circulo((cx, cy), 36.5)
    l.cruz_centro((cx, cy), 36.5)
    l.cota_h((cx - w / 2, cy + lg / 2), (cx + w / 2, cy + lg / 2), cy + lg / 2 + 200)
    l.cota_v((cx + w / 2, cy + lg / 2), (cx + w / 2, cy - lg / 2), cx + w / 2 + 200)
    l.texto(cx, cy - 70, "EJE DE INCLINACIÓN (BISAGRA)", 1.8, "CENTER")
    l.titulo_vista(cx, cy + lg / 2 + 350, f"ARREGLO SOLAR {p.PANELES_SOLARES} x {p.PANEL_SOLAR_DIM[0]}x{p.PANEL_SOLAR_DIM[1]}")


def _detalle_inclinacion(l: Lamina, ox: float, oz: float):
    t = lambda x, z: (ox + x, oz + z)  # noqa: E731
    l.rect(*t(-p.SOLAR_POSTE.ancho / 2, -350), p.SOLAR_POSTE.ancho, 350)
    l.rect(*t(-36.5, -250), 73, 250, "DETALLE")  # collarín de 2½"
    l.circulo(t(0, 0), 12)
    for ang in ANGULOS_PANEL:
        a = radians(ang)
        capa = "CONTORNO" if ang == p.SOLAR_INCLINACION_OPER_GRADOS else "OCULTO"
        fin = (PUNTAL_BRAZO * cos(a), PUNTAL_BRAZO * sin(a))
        l.linea(t(-300 * cos(a), -300 * sin(a)), t(fin[0] + 300 * cos(a), fin[1] + 300 * sin(a)), capa)
        l.linea(t(0, -PUNTAL_BAJO_BISAGRA), t(*fin), "MOVIL" if capa == "CONTORNO" else "OCULTO")
    l.circulo(t(0, -PUNTAL_BAJO_BISAGRA), 8)
    l.titulo_vista(ox, oz + 650, "DETALLE DE INCLINACIÓN")


def dibujar() -> Lamina:
    l = Lamina("L-05", "Bastidor de pantalla y soporte solar", ESCALA)
    s = ESCALA
    _bastidor_frontal(l, 95 * s, 175 * s)
    _corte_lateral(l, 190 * s, 175 * s)
    _arreglo_solar(l, 85 * s, 82 * s)
    _detalle_inclinacion(l, 185 * s, 95 * s)

    filas = [[f"{a}°", f"{largo_puntal(a):.0f}"] for a in ANGULOS_PANEL]
    y = l.tabla(165, 62, ["ÁNGULO", "PUNTAL (ejes)"], filas, [16, 26], alto_fila=4.2, alto_texto=1.9)
    y = tabla_despiece(l, 230, 282, "L-05")
    l.notas(232 * s, (y - 5) * s, [
        "NOTAS:",
        "1. El poste SO-02 (2\" SCH40) se suelda a la tapa del mástil interior. El collarín",
        "   de 2½\" gira sobre él y se traba con un perno M12 para orientar los paneles",
        "   hacia el norte, sin depender de hacia dónde mira la pantalla.",
        "2. Puntal telescópico (tubo de 1\" dentro de 1¼\") con pasador Ø10; las posiciones",
        "   están en la tabla. En transporte y con viento fuerte, usar 0°.",
        f"3. Inclinación de diseño: {p.SOLAR_INCLINACION_OPER_GRADOS}° (latitudes de Bolivia: 10° a 23° S).",
        "4. Los módulos se fijan con grapas de aluminio y pernos inoxidables M8.",
        f"5. Bastidor: 4 pernos M12 al cabezal MA-07 y {2 * PERNOS_POSTE + 2} pernos M10 al gabinete.",
        "   Soldar en plantilla; la distancia entre los agujeros",
        "   se ajusta al gabinete definitivo (Fase 2).",
        *NOTAS_SOLDADURA[:2],
    ], alto=1.9)
    return l
