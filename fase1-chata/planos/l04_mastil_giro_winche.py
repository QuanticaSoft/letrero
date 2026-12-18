"""L-04 Mástil telescópico, base giratoria y winche."""
from math import cos, radians, sin

import params as p
from planos.comun import PROYECTO, REVISION, NOTAS_SOLDADURA, tabla_despiece
from comun.lamina import Lamina

ESCALA = 10
R_DISCO = p.DISCO_GIRO_DIAM / 2
D_AGUJERO = p.PASADOR_DIAM + 1
UHMW = 5  # espesor de las pastillas y bujes


def _base_giratoria(l: Lamina, ox: float, oz: float):
    """Corte vertical por el eje del mástil. La horizontal es la X local (0 en el eje del mástil)."""
    t = lambda x, z: (ox + x, oz + z)  # noqa: E731
    for xt in p.TRAVESANOS_MASTIL_X:
        l.tubo_seccion(*t(xt - p.MASTIL_X, (p.Z_CHASIS_INF + p.Z_CHASIS_SUP) / 2), p.TRAVESANO_MASTIL.ancho,
                       p.TRAVESANO_MASTIL.alto, p.TRAVESANO_MASTIL.espesor)
    ax, ay = p.PLACA_BASE_MASTIL
    l.rect(*t(-ax / 2, p.Z_CHASIS_SUP), ax, 12)
    l.rect(*t(-ax / 2, p.Z_CHASIS_INF - 12), ax, 12)
    rc, ec = p.CAMISA_GIRO.ancho / 2, p.CAMISA_GIRO.espesor
    re, ee = p.ESPIGA_GIRO.ancho / 2, p.ESPIGA_GIRO.espesor
    z0, z1 = p.CAMISA_GIRO_Z
    for sx in (-1, 1):
        l.rect(*t(sx * rc - (ec if sx > 0 else 0), z0), ec, z1 - z0)
        l.rect(*t(sx * re - (ee if sx > 0 else 0), z1 + 12 - 300), ee, 300)
        for zb in (z0 + 10, z1 - 70):
            l.rect(*t(sx * (rc - ec) - (UHMW if sx > 0 else 0), zb), UHMW, 60, "DETALLE")
    l.rect(*t(-R_DISCO, z1), 2 * R_DISCO, 12)
    l.rect(*t(-R_DISCO, z1 + 12), 2 * R_DISCO, 12)
    l.rect(*t(-p.MASTIL_EXT.ancho / 2, p.Z_MASTIL_EXT_INF), p.MASTIL_EXT.ancho, 250)
    l.linea(t(-p.MASTIL_EXT.ancho / 2 - 20, p.Z_MASTIL_EXT_INF + 250), t(p.MASTIL_EXT.ancho / 2 + 20,
                                                                         p.Z_MASTIL_EXT_INF + 250), "DETALLE")
    xp = p.PCD_DISCO_GIRO / 2
    l.rect(*t(xp - p.PASADOR_DIAM / 2, z1 - 20), p.PASADOR_DIAM, 80, "MOVIL")
    l.eje(t(0, z0 - 80), t(0, p.Z_MASTIL_EXT_INF + 300))
    l.cota_v(t(-rc, z1), t(-rc, z0), ox - 260)
    l.cota_h(t(-R_DISCO, z1 + 24), t(R_DISCO, z1 + 24), oz + z1 + 120, f"Ø{p.DISCO_GIRO_DIAM}")
    l.cota_h(t(-ax / 2, p.Z_CHASIS_INF - 12), t(ax / 2, p.Z_CHASIS_INF - 12), oz + p.Z_CHASIS_INF - 150)
    l.etiqueta(t(xp, z1 + 40), t(xp + 150, z1 + 250), f"PASADOR Ø{p.PASADOR_DIAM} DE TRABA DE GIRO")
    l.etiqueta(t(rc - ec - 3, z0 + 40), t(rc + 150, z0 - 20), "BUJE UHMW e=5")
    l.etiqueta(t(-re, z0 - 30), t(-re - 120, z0 - 120), "ESPIGA 5\" SCH40 (MA-04)", )
    l.etiqueta(t(-rc, z1 - 150), t(-rc - 100, z1 + 220), "CAMISA 6\" SCH40 (MA-01)")
    l.titulo_vista(ox, oz + p.Z_MASTIL_EXT_INF + 380, "CORTE A-A: BASE GIRATORIA")


def _mastil_exterior(l: Lamina, ox: float, oz: float):
    t = lambda x, z: (ox + x, oz + z)  # noqa: E731
    a = p.MASTIL_EXT.ancho
    l.rect(*t(-a / 2, p.Z_MASTIL_EXT_INF), a, p.MASTIL_EXT_LARGO)
    l.rect(*t(-p.ESPIGA_GIRO.ancho / 2, p.CAMISA_GIRO_Z[1] + 12 - 300), p.ESPIGA_GIRO.ancho, 300)
    l.rect(*t(-R_DISCO, p.CAMISA_GIRO_Z[1] + 12), 2 * R_DISCO, 12)
    l.circulo(t(0, p.Z_PASADOR_ALTURA), D_AGUJERO / 2)
    l.cruz_centro(t(0, p.Z_PASADOR_ALTURA), D_AGUJERO / 2)
    # Ranura para la polea, arriba
    l.rect(*t(-15, p.Z_MASTIL_EXT_SUP - 140), 30, 120, "DETALLE")
    # Pastillas UHMW internas, arriba
    l.rect(*t(-a / 2 + 4, p.Z_MASTIL_EXT_SUP - 100), UHMW, 80, "OCULTO")
    l.rect(*t(a / 2 - 4 - UHMW, p.Z_MASTIL_EXT_SUP - 100), UHMW, 80, "OCULTO")
    # Soporte del winche (lateral)
    l.rect(*t(a / 2, 1020), 10, 160)
    l.rect(*t(a / 2 + 10, 1040), 110, 120, "MOVIL")
    l.eje(t(0, p.CAMISA_GIRO_Z[0] - 80), t(0, p.Z_MASTIL_EXT_SUP + 100))
    xl = ox - a / 2 - 120
    l.cota_v(t(-a / 2, p.Z_MASTIL_EXT_SUP), t(-a / 2, p.Z_MASTIL_EXT_INF), xl, f"{p.MASTIL_EXT_LARGO:.0f}")
    l.cota_v(t(a / 2, p.Z_MASTIL_EXT_SUP), t(a / 2, p.Z_PASADOR_ALTURA), ox + a / 2 + 200)
    l.cota_v(t(a / 2, 1100), t(a / 2, p.Z_MASTIL_EXT_INF), ox + a / 2 + 200)
    l.cota_h(t(-a / 2, p.Z_MASTIL_EXT_SUP), t(a / 2, p.Z_MASTIL_EXT_SUP), oz + p.Z_MASTIL_EXT_SUP + 120)
    l.etiqueta(t(a / 2 + 60, 1100), t(a / 2 + 250, 1350), "WINCHE CO-07")
    l.etiqueta(t(0, p.Z_PASADOR_ALTURA), t(-300, p.Z_PASADOR_ALTURA - 200), f"Ø{D_AGUJERO} PASANTE")
    l.etiqueta(t(0, p.Z_MASTIL_EXT_SUP - 80), t(-300, p.Z_MASTIL_EXT_SUP + 60), "RANURA 30x120 Y POLEA Ø100")
    l.titulo_vista(ox, oz + p.Z_MASTIL_EXT_SUP + 280, "MA-05 MÁSTIL EXTERIOR")


def _mastil_interior(l: Lamina, ox: float, oz: float):
    """Vista lateral del mástil interior (la horizontal es Y: la pantalla queda a la derecha)."""
    t = lambda y, z: (ox + y, oz + z)  # noqa: E731
    a, largo = p.MASTIL_INT.ancho, p.MASTIL_INT_LARGO
    l.rect(*t(-a / 2, 0), a, largo)
    l.rect(*t(-70, largo), 300, 12)  # cabezal MA-07, vuela hacia la pantalla
    y_viga = p.Y_DORSO_PANTALLA - p.BASTIDOR.ancho / 2
    l.rect(*t(y_viga - p.BASTIDOR.ancho / 2, largo - p.BASTIDOR.alto), p.BASTIDOR.ancho, p.BASTIDOR.alto, "MOVIL")
    # Agujeros para el pasador de altura (uno por posición)
    cotas = []
    for z_pant in p.POSICIONES_PANTALLA_Z:
        d = p.z_tope_mastil_int(z_pant) - p.Z_PASADOR_ALTURA
        l.circulo(t(0, largo - d), D_AGUJERO / 2)
        l.cruz_centro(t(0, largo - d), D_AGUJERO / 2)
        cotas.append((d, z_pant))
    # Pastillas UHMW abajo y argolla del cable
    l.rect(*t(-a / 2 - UHMW, 40), UHMW, 80, "DETALLE")
    l.rect(*t(a / 2, 40), UHMW, 80, "DETALLE")
    l.rect(*t(-6, -60), 12, 60)
    l.circulo(t(0, -35), 7)
    l.eje(t(0, -100), t(0, largo + 150))
    for i, (d, z_pant) in enumerate(sorted(cotas)):
        l.cota_v(t(0, largo), t(0, largo - d), ox - a / 2 - 120 - i * 140, f"{d:.0f}")
        l.texto(ox + a / 2 + 30, oz + largo - d - 10, f"Pantalla a {z_pant} mm", 1.8)
    l.cota_v(t(a / 2, largo), t(a / 2, 0), ox + a / 2 + 330)
    l.cota_h(t(-70, largo + 12), t(230, largo + 12), oz + largo + 120)
    l.etiqueta(t(0, -35), t(-250, -120), "ARGOLLA DEL CABLE, Pl. 60x12")
    l.titulo_vista(ox + 50, oz + largo + 280, "MA-06 MÁSTIL INTERIOR")


def _disco(l: Lamina, cx: float, cy: float):
    l.circulo((cx, cy), R_DISCO)
    l.rect_centro(cx, cy, p.MASTIL_EXT.ancho, p.MASTIL_EXT.ancho, "OCULTO")
    l.circulo((cx, cy), p.PCD_DISCO_GIRO / 2, "EJES")
    for i in range(p.DISCO_GIRO_AGUJEROS):
        a = radians(i * 360 / p.DISCO_GIRO_AGUJEROS)
        l.circulo((cx + p.PCD_DISCO_GIRO / 2 * cos(a), cy + p.PCD_DISCO_GIRO / 2 * sin(a)), D_AGUJERO / 2)
    l.cruz_centro((cx, cy), R_DISCO)
    l.texto(cx, cy - R_DISCO - 70, f"MA-03 DISCO Ø{p.DISCO_GIRO_DIAM}x{p.DISCO_GIRO_ESP}", 2.2, "CENTER")
    l.texto(cx, cy - R_DISCO - 105, f"{p.DISCO_GIRO_AGUJEROS} AGUJEROS Ø{D_AGUJERO} EN PCD {p.PCD_DISCO_GIRO} (cada {360 // p.DISCO_GIRO_AGUJEROS}°)", 1.9,
            "CENTER")
    l.texto(cx, cy - R_DISCO - 135, "BRIDA DE LA CAMISA: igual, con 1 agujero", 1.9, "CENTER")


def _placa_base(l: Lamina, cx: float, cy: float):
    ax, ay = p.PLACA_BASE_MASTIL
    l.rect_centro(cx, cy, ax, ay)
    l.circulo((cx, cy), p.CAMISA_GIRO.ancho / 2 + 1)
    l.cruz_centro((cx, cy), p.CAMISA_GIRO.ancho / 2)
    l.cota_h((cx - ax / 2, cy - ay / 2), (cx + ax / 2, cy - ay / 2), cy - ay / 2 - 80)
    l.cota_v((cx + ax / 2, cy + ay / 2), (cx + ax / 2, cy - ay / 2), cx + ax / 2 + 80)
    l.texto(cx, cy - ay / 2 - 160, f"MA-02 PLACA {ax}x{ay}x12 (x2), AGUJERO Ø{p.CAMISA_GIRO.ancho + 2:.0f}", 1.9,
            "CENTER")


def dibujar() -> Lamina:
    l = Lamina("L-04", "Mástil, giro y winche", ESCALA, PROYECTO, REVISION)
    s = ESCALA
    _base_giratoria(l, 60 * s, 55 * s - p.CAMISA_GIRO_Z[0] + 30 * s)
    _mastil_exterior(l, 130 * s, 40 * s - (p.CAMISA_GIRO_Z[1] + 12 - 300))
    _mastil_interior(l, 185 * s, 55 * s)
    _disco(l, 262 * s, 90 * s)
    _placa_base(l, 330 * s, 90 * s)

    y = tabla_despiece(l, 230, 282, "L-04")
    l.notas(232 * s, (y - 5) * s, [
        "NOTAS:",
        "1. Pasadores Ø16 de SAE 1045 con chaveta R; uno de giro y uno de altura.",
        "2. Cable de 5 mm: del winche, sube por la ranura, pasa por la polea del tope del",
        "   mástil exterior y baja por dentro hasta la argolla del mástil interior.",
        "3. Antes de bajar el mástil: subirlo 20 mm con el winche y sacar el pasador.",
        "4. Pastillas UHMW pegadas y atornilladas (M6 avellanado).",
        "5. Pasadores y bujes: grasa de litio. El mástil interior va sin pintar en la zona",
        "   de deslizamiento (galvanizado en frío).",
        *NOTAS_SOLDADURA[:3],
    ], alto=1.9)
    return l
