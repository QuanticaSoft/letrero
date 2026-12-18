"""Vistas generales del conjunto, derivadas de params.py.

Cada función dibuja en la lámina con un origen (ox, oy) en mm de modelo.
- lateral:   horizontal = X (enganche a la derecha), vertical = Z
- posterior: horizontal = -Y (como se ve desde atrás), vertical = Z
- planta:    horizontal = X, vertical = Y
"""
from math import atan2, cos, degrees, hypot, radians, sin

import params as p

R_RUEDA = p.RUEDA_DIAM / 2
R_ARO = 14 * 25.4 / 2
Y_RUEDA = p.TROCHA / 2
R_DISCO = p.DISCO_GIRO_DIAM / 2
LANZA_Y_BASE = p.CHASIS_ANCHO / 2 - p.LANZA.ancho / 2


def _ops(ox, oy):
    return lambda a, b: (ox + a, oy + b)


def poligono_tubo(p1, p2, ancho):
    """Las 4 esquinas de un tubo recto de `ancho` entre p1 y p2, en planta."""
    ang = atan2(p2[1] - p1[1], p2[0] - p1[0])
    nx, ny = -sin(ang) * ancho / 2, cos(ang) * ancho / 2
    return [(p1[0] + nx, p1[1] + ny), (p2[0] + nx, p2[1] + ny), (p2[0] - nx, p2[1] - ny), (p1[0] - nx, p1[1] - ny)]


def geometria_lanza():
    largo = hypot(p.LANZA_X_APICE - p.CHASIS_X_DEL, LANZA_Y_BASE)
    angulo = degrees(atan2(LANZA_Y_BASE, p.LANZA_X_APICE - p.CHASIS_X_DEL))
    return largo, angulo


def z_tope(z_pant):
    return p.z_tope_mastil_int(z_pant)


def lateral(l, ox, oy, z_pant, desplegado):
    t = _ops(ox, oy)
    tope = z_tope(z_pant)
    l.linea(t(p.CHASIS_X_TRAS - 400, 0), t(p.X_ENGANCHE + 300, 0), "DETALLE")
    # Rueda y guardabarros
    l.circulo(t(0, p.Z_EJE), R_RUEDA)
    l.circulo(t(0, p.Z_EJE), R_ARO, "DETALLE")
    l.circulo(t(0, p.Z_EJE), 60, "DETALLE")
    l.arco(t(0, p.Z_EJE), R_RUEDA + 45, 10, 170, "DETALLE")
    # Chasis, lanza y enganche
    l.rect(*t(p.CHASIS_X_TRAS, p.Z_CHASIS_INF), p.CHASIS_X_DEL - p.CHASIS_X_TRAS, p.LARGUERO.alto)
    l.rect(*t(p.CHASIS_X_DEL, p.Z_CHASIS_INF), p.LANZA_X_APICE - p.CHASIS_X_DEL, p.LANZA.alto)
    l.polilinea([t(p.LANZA_X_APICE, p.Z_CHASIS_INF), t(p.X_ENGANCHE - 30, p.Z_ENGANCHE - 35),
                 t(p.X_ENGANCHE + 30, p.Z_ENGANCHE - 35), t(p.X_ENGANCHE + 30, p.Z_ENGANCHE + 40),
                 t(p.LANZA_X_APICE, p.Z_CHASIS_INF + p.LANZA.alto)], True)
    l.circulo(t(p.X_ENGANCHE, p.Z_ENGANCHE), 25.4, "DETALLE")
    # Rueda jockey
    zj = 0 if desplegado else 180
    l.rect(*t(p.X_RUEDA_JOCKEY - 30, zj + 200), 60, 650)
    l.circulo(t(p.X_RUEDA_JOCKEY, zj + 100), 100)
    l.rect(*t(p.X_RUEDA_JOCKEY - 15, zj + 850), 30, 120, "DETALLE")
    # Camisas y gatos
    for x in (*p.ESTAB_X_TRAS, *p.ESTAB_X_DEL):
        l.rect_centro(*t(x, p.Z_CAMISA_SUP - p.CAMISA_ESTAB.alto / 2), p.CAMISA_ESTAB.ancho, p.CAMISA_ESTAB.alto,
                      "DETALLE")
    for x in (p.ESTAB_X_TRAS[0], p.ESTAB_X_DEL[0]):
        if desplegado:
            l.rect(*t(x - 25, 10), 50, p.Z_CAMISA_SUP - 10)
            l.rect(*t(x - 75, 0), 150, 10)
        else:
            l.rect(*t(x - 300, p.Z_CAMISA_SUP - 140), 600, 50)
    # Cajón
    l.rect(*t(p.CAJON_X[0], p.CAJON_RIEL_Z), p.CAJON_X[1] - p.CAJON_X[0], p.CAJON_ALTO)
    l.rect(*t(p.CAJON_X[0] - 30, p.Z_CHASIS_SUP), p.CAJON_X[1] - p.CAJON_X[0] + 60, 50, "DETALLE")
    _mastil_lateral(l, t, z_pant, tope)
    # Pantalla y arreglo solar
    if desplegado:
        x_dorso = p.MASTIL_X - p.Y_DORSO_PANTALLA
        l.rect(*t(x_dorso - p.PANTALLA_PROF, z_pant), p.PANTALLA_PROF, p.PANTALLA_ALTO, "MOVIL")
        l.rect(*t(x_dorso, tope - 60), p.Y_DORSO_PANTALLA - p.MASTIL_EXT.ancho / 2, 60, "DETALLE")
        zc = tope + p.SOLAR_ALTURA_SOBRE_TOPE
        l.rect_rotado(*t(p.MASTIL_X, zc), p.SOLAR_ARREGLO_LARGO, 55, p.SOLAR_INCLINACION_OPER_GRADOS, "MOVIL")
    else:
        l.rect(*t(p.MASTIL_X - p.PANTALLA_ANCHO / 2, z_pant), p.PANTALLA_ANCHO, p.PANTALLA_ALTO, "MOVIL")
        zc = tope + p.SOLAR_ALTURA_SOBRE_TOPE
        l.rect(*t(p.MASTIL_X - p.SOLAR_ARREGLO_LARGO / 2, zc - 20), p.SOLAR_ARREGLO_LARGO, 55, "MOVIL")
    l.rect(*t(p.MASTIL_X - 30, tope), 60, p.SOLAR_ALTURA_SOBRE_TOPE - 20, "DETALLE")
    l.eje(t(p.MASTIL_X, p.CAMISA_GIRO_Z[0] - 50), t(p.MASTIL_X, tope + 400))
    l.eje(t(0, -100), t(0, p.RUEDA_DIAM + 100))


def _mastil_lateral(l, t, z_pant, tope):
    x = p.MASTIL_X
    l.rect(*t(x - p.CAMISA_GIRO.ancho / 2, p.CAMISA_GIRO_Z[0]), p.CAMISA_GIRO.ancho,
           p.CAMISA_GIRO_Z[1] - p.CAMISA_GIRO_Z[0], "OCULTO")
    l.rect(*t(x - R_DISCO, p.CAMISA_GIRO_Z[1]), 2 * R_DISCO, 2 * p.DISCO_GIRO_ESP)
    l.rect(*t(x - p.MASTIL_EXT.ancho / 2, p.Z_MASTIL_EXT_INF), p.MASTIL_EXT.ancho, p.MASTIL_EXT_LARGO)
    z_inf_int = tope - p.MASTIL_INT_LARGO
    if tope > p.Z_MASTIL_EXT_SUP:
        l.rect(*t(x - p.MASTIL_INT.ancho / 2, p.Z_MASTIL_EXT_SUP), p.MASTIL_INT.ancho, tope - p.Z_MASTIL_EXT_SUP)
    l.rect(*t(x - p.MASTIL_INT.ancho / 2, z_inf_int), p.MASTIL_INT.ancho,
           min(tope, p.Z_MASTIL_EXT_SUP) - z_inf_int, "OCULTO")
    l.rect(*t(x - 150, tope), 300, 12)
    # Winche en la cara trasera del mástil exterior
    l.rect(*t(x - p.MASTIL_EXT.ancho / 2 - 110, 1020), 110, 160, "DETALLE")
    l.circulo(t(x - p.MASTIL_EXT.ancho / 2 - 55, 1100), 40, "DETALLE")


def posterior(l, ox, oy, z_pant, desplegado):
    t = _ops(ox, oy)
    tope = z_tope(z_pant)
    yg = p.Y_GATO_DESPLEGADO if desplegado else p.Y_GATO_RECOGIDO
    l.linea(t(-yg - 300, 0), t(yg + 300, 0), "DETALLE")
    for s in (-1, 1):
        l.rect_centro(*t(s * Y_RUEDA, R_RUEDA), p.RUEDA_ANCHO, p.RUEDA_DIAM)
        l.rect_centro(*t(s * Y_RUEDA, p.RUEDA_DIAM + 30), p.RUEDA_ANCHO + 50, 20, "DETALLE")
        l.rect_centro(*t(s * (p.CHASIS_ANCHO / 2 - 100), p.Z_CHASIS_INF + 50), 120, 50, "DETALLE")
        if desplegado:
            l.rect(*t(s * yg - 25, 10), 50, p.Z_CAMISA_SUP - 10)
            l.rect(*t(s * yg - 75, 0), 150, 10)
    l.rect(*t(-p.CHASIS_ANCHO / 2, p.Z_CHASIS_INF), p.CHASIS_ANCHO, p.LARGUERO.alto)
    l.rect(*t(-yg - 40, p.Z_CAMISA_SUP - p.BRAZO_ESTAB.alto - 5), 2 * yg + 80, p.BRAZO_ESTAB.alto, "DETALLE")
    l.rect(*t(-p.CAJON_ANCHO / 2, p.CAJON_RIEL_Z), p.CAJON_ANCHO, p.CAJON_ALTO)
    l.rect(*t(-p.MASTIL_EXT.ancho / 2, p.Z_MASTIL_EXT_INF), p.MASTIL_EXT.ancho, p.MASTIL_EXT_LARGO, "OCULTO")
    l.rect(*t(-R_DISCO, p.CAMISA_GIRO_Z[1]), 2 * R_DISCO, 2 * p.DISCO_GIRO_ESP)
    l.rect(*t(-p.MASTIL_EXT.ancho / 2, p.Z_MASTIL_EXT_INF), p.MASTIL_EXT.ancho,
           min(z_pant, p.Z_MASTIL_EXT_SUP) - p.Z_MASTIL_EXT_INF)
    # Pantalla de frente, con marco perimetral y matriz LED indicada
    l.rect(*t(-p.PANTALLA_ANCHO / 2, z_pant), p.PANTALLA_ANCHO, p.PANTALLA_ALTO, "MOVIL")
    l.rect(*t(-p.PANTALLA_ANCHO / 2 + 60, z_pant + 60), p.PANTALLA_ANCHO - 120, p.PANTALLA_ALTO - 120, "DETALLE")
    zc = tope + p.SOLAR_ALTURA_SOBRE_TOPE
    alto_proy = p.SOLAR_ARREGLO_LARGO * sin(radians(p.SOLAR_INCLINACION_OPER_GRADOS)) if desplegado else 55
    l.rect_centro(*t(0, zc + alto_proy / 2 - 20), p.SOLAR_ARREGLO_ANCHO, alto_proy, "MOVIL")
    l.linea(t(0, zc + alto_proy - 20), t(0, zc - 20), "DETALLE")
    l.rect(*t(-30, tope), 60, p.SOLAR_ALTURA_SOBRE_TOPE - 20, "DETALLE")
    l.eje(t(0, -100), t(0, tope + alto_proy + 300))


def planta(l, ox, oy, desplegado, con_pantalla=True):
    t = _ops(ox, oy)
    w = p.CHASIS_ANCHO / 2
    ancho_l = p.LARGUERO.ancho
    # Largueros y travesaños
    for s in (-1, 1):
        y0 = w - ancho_l if s > 0 else -w
        l.rect(*t(p.CHASIS_X_TRAS, y0), p.CHASIS_X_DEL - p.CHASIS_X_TRAS, ancho_l)
    for x in (p.CHASIS_X_TRAS + ancho_l / 2, p.CHASIS_X_DEL - ancho_l / 2, *p.TRAVESANOS_INTERMEDIOS_X):
        l.rect_centro(*t(x, 0), p.TRAVESANO.ancho, p.CHASIS_ANCHO - 2 * ancho_l)
    for x in p.TRAVESANOS_MASTIL_X:
        l.rect_centro(*t(x, 0), p.TRAVESANO_MASTIL.ancho, p.CHASIS_ANCHO - 2 * ancho_l)
    # Lanza
    for s in (-1, 1):
        pts = poligono_tubo((p.CHASIS_X_DEL, s * LANZA_Y_BASE), (p.LANZA_X_APICE, 0), p.LANZA.ancho)
        l.polilinea([t(*q) for q in pts], True)
    l.rect(*t(p.LANZA_X_APICE - 150, -60), p.ENGANCHE_LARGO + 150 + 30, 120)
    l.circulo(t(p.X_ENGANCHE, 0), 25.4, "DETALLE")
    l.circulo(t(p.X_RUEDA_JOCKEY, LANZA_Y_BASE * (p.LANZA_X_APICE - p.X_RUEDA_JOCKEY)
                / (p.LANZA_X_APICE - p.CHASIS_X_DEL) + 60), 45, "DETALLE")
    # Ruedas y guardabarros
    for s in (-1, 1):
        l.rect_centro(*t(0, s * Y_RUEDA), p.RUEDA_DIAM, p.RUEDA_ANCHO)
        l.rect_centro(*t(0, s * Y_RUEDA), p.RUEDA_DIAM + 120, p.RUEDA_ANCHO + 50, "DETALLE")
    # Estabilizadores
    yg = p.Y_GATO_DESPLEGADO if desplegado else p.Y_GATO_RECOGIDO
    for x_izq, x_der in (p.ESTAB_X_TRAS, p.ESTAB_X_DEL):
        for x, s in ((x_izq, 1), (x_der, -1)):
            l.rect_centro(*t(x, 0), p.CAMISA_ESTAB.ancho, p.CHASIS_ANCHO, "OCULTO")
            y_ext = s * (yg - p.ESTAB_OFFSET_GATO)
            l.rect(*t(x - p.BRAZO_ESTAB.ancho / 2, min(s * w, y_ext)), p.BRAZO_ESTAB.ancho, abs(y_ext - s * w))
            l.circulo(t(x, s * yg), 40)
            l.cruz_centro(t(x, s * yg), 40)
    # Mástil, disco y cajón
    l.rect_centro(*t(p.MASTIL_X, p.MASTIL_Y), p.MASTIL_EXT.ancho, p.MASTIL_EXT.ancho)
    l.circulo(t(p.MASTIL_X, p.MASTIL_Y), R_DISCO, "OCULTO")
    l.rect(*t(p.CAJON_X[0], -p.CAJON_ANCHO / 2), p.CAJON_X[1] - p.CAJON_X[0], p.CAJON_ANCHO, "OCULTO")
    if con_pantalla and desplegado:
        x_dorso = p.MASTIL_X - p.Y_DORSO_PANTALLA
        l.rect(*t(x_dorso - p.PANTALLA_PROF, -p.PANTALLA_ANCHO / 2), p.PANTALLA_PROF, p.PANTALLA_ANCHO, "MOVIL")
    l.eje(t(p.CHASIS_X_TRAS - 150, 0), t(p.X_ENGANCHE + 150, 0))
    l.eje(t(0, -Y_RUEDA - 250), t(0, Y_RUEDA + 250))


def ancho_total(desplegado=False):
    """Ancho máximo, con guardabarros, o con los gatos extendidos."""
    guardabarros = Y_RUEDA + (p.RUEDA_ANCHO + 50) / 2
    return 2 * max(guardabarros, (p.Y_GATO_DESPLEGADO + 75) if desplegado else 0)


def angulo_lanza_rad():
    return atan2(LANZA_Y_BASE, p.LANZA_X_APICE - p.CHASIS_X_DEL)
