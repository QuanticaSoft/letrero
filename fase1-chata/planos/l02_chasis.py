"""L-02 Chasis. Las cotas de fabricación se toman desde el extremo trasero del chasis."""
import params as p
from planos.comun import PROYECTO, REVISION, NOTAS_SOLDADURA, seccion_tubo, tabla_despiece
from comun.lamina import Lamina

ESCALA = 15
FACTOR_DETALLE = 3  # las secciones se dibujan a 1:5


def _travesanos():
    """(x del centro, perfil) de todos los travesaños."""
    extremos = [(p.CHASIS_X_TRAS + p.TRAVESANO.ancho / 2, p.TRAVESANO), (p.CHASIS_X_DEL - p.TRAVESANO.ancho / 2,
                                                                          p.TRAVESANO)]
    intermedios = [(x, p.TRAVESANO) for x in p.TRAVESANOS_INTERMEDIOS_X]
    mastil = [(x, p.TRAVESANO_MASTIL) for x in p.TRAVESANOS_MASTIL_X]
    return sorted(extremos + intermedios + mastil, key=lambda t: t[0])


def dibujar() -> Lamina:
    l = Lamina("L-02", "Chasis", ESCALA, PROYECTO, REVISION)
    s = ESCALA
    w = p.CHASIS_ANCHO / 2
    ancho_l = p.LARGUERO.ancho
    largo = p.CHASIS_X_DEL - p.CHASIS_X_TRAS

    # --- PLANTA (origen: extremo trasero, línea central) ---
    ox, oy = 30 * s, 192 * s
    X = lambda x: ox + x - p.CHASIS_X_TRAS  # noqa: E731
    for sy in (-1, 1):
        y0 = w - ancho_l if sy > 0 else -w
        l.rect(X(p.CHASIS_X_TRAS), oy + y0, largo, ancho_l)
    trav = _travesanos()
    for x, perfil in trav:
        l.rect_centro(X(x), oy, perfil.ancho, p.CHASIS_ANCHO - 2 * ancho_l)
    # Rieles del cajón y camisas de estabilizadores (bajo el chasis)
    y_riel = p.CAJON_ANCHO / 2 - 25
    for sy in (-1, 1):
        l.rect(X(p.TRAVESANOS_MASTIL_X[1] - 25), oy + sy * y_riel - 25, p.CAJON_X[1] + 100 - p.TRAVESANOS_MASTIL_X[1],
               50, "DETALLE")
    for x in (*p.ESTAB_X_TRAS, *p.ESTAB_X_DEL):
        l.rect_centro(X(x), oy, p.CAMISA_ESTAB.ancho, p.CHASIS_ANCHO, "OCULTO")
    # Placa base del mástil y camisa de giro
    l.rect_centro(X(p.MASTIL_X), oy + p.MASTIL_Y, *p.PLACA_BASE_MASTIL)
    l.circulo((X(p.MASTIL_X), oy + p.MASTIL_Y), p.CAMISA_GIRO.ancho / 2)
    l.cruz_centro((X(p.MASTIL_X), oy + p.MASTIL_Y), p.CAMISA_GIRO.ancho / 2)
    # Eje de ruedas
    l.eje((X(0), oy - w - 250), (X(0), oy + w + 250))
    l.texto(X(0), oy + w + 280, "EJE DE RUEDAS", 2.0, "CENTER")
    l.eje((X(p.CHASIS_X_TRAS) - 150, oy), (X(p.CHASIS_X_DEL) + 150, oy))
    l.titulo_vista(X(p.CHASIS_X_TRAS) + largo / 2, oy + w + 1000, "PLANTA DEL CHASIS")

    # Cotas encadenadas de los travesaños (a sus centros), desde el extremo trasero
    y_cota = oy + w + 150
    puntos = [p.CHASIS_X_TRAS] + [x for x, _ in trav[1:-1]] + [p.CHASIS_X_DEL]
    for a, b in zip(puntos, puntos[1:]):
        l.cota_h((X(a), oy + w), (X(b), oy + w), y_cota)
    l.cota_h((X(p.CHASIS_X_TRAS), oy + w), (X(p.CHASIS_X_DEL), oy + w), y_cota + 400)
    l.cota_h((X(p.CHASIS_X_TRAS), oy - w), (X(0), oy - w), oy - w - 200, f"{-p.CHASIS_X_TRAS:.0f} (EJE)")
    l.cota_h((X(p.CHASIS_X_TRAS), oy - w), (X(p.MASTIL_X), oy - w), oy - w - 400, f"{p.MASTIL_X - p.CHASIS_X_TRAS:.0f} (MÁSTIL)")
    l.cota_v((X(p.CHASIS_X_DEL), oy + w), (X(p.CHASIS_X_DEL), oy - w), X(p.CHASIS_X_DEL) + 200)
    l.cota_v((X(p.CHASIS_X_DEL) - ancho_l, oy + w - ancho_l), (X(p.CHASIS_X_DEL) - ancho_l, oy - w + ancho_l),
             X(p.CHASIS_X_DEL) + 400)
    l.etiqueta((X(p.ESTAB_X_DEL[1]), oy - w + 200), (X(p.CHASIS_X_DEL) + 150, oy - w - 250),
               "CAMISAS DE ESTABILIZADOR (BAJO EL CHASIS, VER L-07)")
    l.etiqueta((X(p.CAJON_X[0] + 200), oy - y_riel), (X(p.CHASIS_X_DEL) + 150, oy - w - 520),
               "RIELES DEL CAJÓN, ÁNGULO 50x50x5")

    # --- VISTA LATERAL (z real) ---
    oz = 78 * s - p.Z_CHASIS_INF
    l.rect(X(p.CHASIS_X_TRAS), oz + p.Z_CHASIS_INF, largo, p.LARGUERO.alto)
    for x in (*p.ESTAB_X_TRAS, *p.ESTAB_X_DEL):
        l.rect_centro(X(x), oz + p.Z_CAMISA_SUP - p.CAMISA_ESTAB.alto / 2, p.CAMISA_ESTAB.ancho,
                      p.CAMISA_ESTAB.alto)
    l.rect(X(p.CAJON_X[0] - 30), oz + p.Z_CHASIS_SUP, p.CAJON_X[1] - p.CAJON_X[0] + 60, 50, "DETALLE")
    l.rect(X(p.MASTIL_X) - p.CAMISA_GIRO.ancho / 2, oz + p.CAMISA_GIRO_Z[0], p.CAMISA_GIRO.ancho,
           p.CAMISA_GIRO_Z[1] - p.CAMISA_GIRO_Z[0], "OCULTO")
    l.rect(X(p.MASTIL_X) - p.PLACA_BASE_MASTIL[0] / 2, oz + p.Z_CHASIS_SUP, p.PLACA_BASE_MASTIL[0], 12)
    l.rect(X(p.MASTIL_X) - p.PLACA_BASE_MASTIL[0] / 2, oz + p.Z_CHASIS_INF - 12, p.PLACA_BASE_MASTIL[0], 12)
    l.eje((X(0), oz + p.Z_EJE - 100), (X(0), oz + p.Z_CHASIS_SUP + 300))
    l.circulo((X(0), oz + p.Z_EJE), 40, "OCULTO")
    l.cota_v((X(p.CHASIS_X_TRAS), oz + p.Z_CHASIS_SUP), (X(p.CHASIS_X_TRAS), oz + p.Z_CHASIS_INF),
             X(p.CHASIS_X_TRAS) - 200)
    l.cota_v((X(p.CHASIS_X_DEL), oz + p.Z_CHASIS_INF), (X(p.CHASIS_X_DEL), oz + p.Z_EJE),
             X(p.CHASIS_X_DEL) + 250, f"{p.Z_CHASIS_INF - p.Z_EJE:.0f} (EJE-CHASIS)")
    l.titulo_vista(X(p.CHASIS_X_TRAS) + largo / 2, oz + p.Z_CHASIS_SUP + 300, "VISTA LATERAL")
    l.notas(X(p.CHASIS_X_TRAS), oz + p.Z_EJE - 300, [
        "Soportes de ballesta (hangers) según el eje comprado (CO-01): soldar bajo los",
        f"largueros, centrados en el EJE a {-p.CHASIS_X_TRAS:.0f} mm del extremo trasero. Alinear el eje",
        "a escuadra con la lanza: diferencia de diagonales < 3 mm.",
    ], alto=2.0)

    # --- SECCIONES 1:5 ---
    xs, ys = 250 * s, 85 * s
    for i, (perfil, cod) in enumerate([(p.LARGUERO, "CH-01/02/03"), (p.TRAVESANO_MASTIL, "CH-08"),
                                       (p.CAMISA_ESTAB, "CH-05"), (p.BRAZO_ESTAB, "CH-06")]):
        cx = xs + i * 40 * s
        seccion_tubo(l, cx, ys, perfil, FACTOR_DETALLE, f"{cod}: {perfil.nombre}")
    l.texto(xs - 10 * s, ys + 22 * s, "SECCIONES DE TUBO — ESCALA 1:5", 2.5)

    # --- DESPIECE Y NOTAS ---
    y = tabla_despiece(l, 230, 282, "L-02")
    l.notas(232 * s, (y - 6) * s, ["NOTAS:", *NOTAS_SOLDADURA,
                                   "Escuadra del chasis: diferencia de diagonales < 3 mm.",
                                   "Travesaños a tope entre largueros; caras superiores enrasadas."], alto=1.9)
    return l
