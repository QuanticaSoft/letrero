"""Única fuente de verdad de la Fase 1 (chata VMS).

Sistema de coordenadas (mm):
  X: eje longitudinal; 0 en el eje de ruedas, positivo hacia el enganche.
  Y: eje lateral; 0 en la línea central, positivo hacia la izquierda (mirando hacia adelante).
  Z: eje vertical; 0 en el suelo.

Los cálculos (calc/), los planos (planos/) y la lista de materiales (bom.py)
leen todo de aquí. Si cambia una medida, se corre build.py y se regenera todo.
"""
from dataclasses import dataclass

from perfiles import A36, A500_B, Perfil, kg_chapa, planchuela, tubo_rect, tubo_redondo

G = 9.81

# --- Criterios de diseño (ver docs/fase1/criterios.md) ---------------------
PESO_SIN_FRENO_MAX_KG = 750  # por encima de esto se exige freno de inercia
PESO_BRUTO_MAX_KG = 1000  # capacidad del acoplador de inercia y margen del eje
FRENO_INERCIA = True
CARGA_LANZA_MIN = 0.07
CARGA_LANZA_MAX = 0.12
ALTURA_TRANSPORTE_MAX = 2600
ALTURA_LIBRE_PANTALLA_MIN = 2100
V_VIENTO_OPERACION_KMH = 80
V_VIENTO_EXTREMO_KMH = 100
FS_VUELCO_OPERACION = 1.5
FS_VUELCO_EXTREMO = 1.0
DENSIDAD_AIRE = 1.225  # kg/m³, nivel del mar (conservador para el altiplano)
CF_PLACA = 1.2  # coeficiente de fuerza de una placa plana rectangular
CF_TUBO_CUADRADO = 2.0
FACTOR_DINAMICO_CAMINO = 2.0  # baches en caminos sin pavimentar
FACTOR_SEGURIDAD_TENSION = 1.67  # ASD: tensión admisible = Fy / 1.67
DEFLEXION_MASTIL_MAX_RATIO = 1 / 100  # flecha máxima en la punta / altura libre

# --- Ruedas y eje (compra) -------------------------------------------------
RUEDA_DIAM = 612  # 185R14C
RUEDA_ANCHO = 185
TROCHA = 1560  # distancia entre centros de ruedas
EJE_CAPACIDAD_KG = 1500
Z_EJE = RUEDA_DIAM / 2

# --- Chasis -----------------------------------------------------------------
LARGUERO = tubo_rect(100, 50, 3)
TRAVESANO = tubo_rect(100, 50, 3)
CHASIS_X_TRAS = -1000
CHASIS_X_DEL = 1500  # +100 en la rev. B para adelantar los gatos delanteros
CHASIS_ANCHO = 1300  # exterior, de larguero a larguero
Z_CHASIS_INF = 450
Z_CHASIS_SUP = Z_CHASIS_INF + LARGUERO.alto
# Posición X del centro de cada travesaño intermedio. Los de los extremos van a tope.
TRAVESANOS_INTERMEDIOS_X = [-650, 750]
# El par de travesaños más pesados recibe el momento de la base del mástil como un par de fuerzas
TRAVESANO_MASTIL = tubo_rect(100, 100, 4)
TRAVESANOS_MASTIL_SEP = 300  # a cada lado del mástil a 150 mm; ver TRAVESANOS_MASTIL_X más abajo

# --- Lanza en A y enganche ----------------------------------------------------
LANZA = tubo_rect(80, 80, 3)
LANZA_X_APICE = 3000
ENGANCHE_LARGO = 250  # del ápice al centro de la bola (acoplador tipo A-frame)
X_ENGANCHE = LANZA_X_APICE + ENGANCHE_LARGO
Z_ENGANCHE = 470
X_RUEDA_JOCKEY = 2500

# --- Estabilizadores (gatos sobre brazos telescópicos laterales) ------------
CAMISA_ESTAB = tubo_rect(80, 80, 4)
BRAZO_ESTAB = tubo_rect(70, 70, 4)
BRAZO_ESTAB_LARGO = 1000
ESTAB_EXTENSION_MAX = 500  # cuánto sale el brazo fuera del larguero
ESTAB_X_TRAS = (-920, -820)  # camisa izquierda y camisa derecha
ESTAB_X_DEL = (1350, 1450)  # rev. B: la dirección crítica de vuelco es hacia el enganche
ESTAB_OFFSET_GATO = 60  # del extremo del brazo al eje del gato
Y_GATO_DESPLEGADO = CHASIS_ANCHO / 2 + ESTAB_EXTENSION_MAX + ESTAB_OFFSET_GATO
Y_GATO_RECOGIDO = CHASIS_ANCHO / 2 + ESTAB_OFFSET_GATO
Z_CAMISA_SUP = Z_CHASIS_INF  # las camisas van soldadas bajo los largueros

# --- Pantalla LED (Fase 2 define el gabinete; aquí solo la envolvente) ------
PANTALLA_ANCHO = 2200
PANTALLA_ALTO = 1300
PANTALLA_PROF = 150
# Peso estimado por la Fase 2 (fase2-pantalla/calc/gabinete.py). La rev. A suponía 150 kg; con menos peso
# arriba la chata pierde estabilidad, por eso fase2-pantalla/calc/acople_fase1.py recalcula la chata con el real.
PANTALLA_KG = 81
PANTALLA_Z_INF_TRANSPORTE = 930
PANTALLA_Z_INF_OPERACION = 2100

# --- Mástil telescópico -------------------------------------------------------
# Detrás del eje (rev. B): con la pantalla de la Fase 2, más liviana, la carga en la lanza pasaba del 12 %.
# A 150 mm la camisa de giro (Ø168) queda libre del tubo del eje, igual que en +150.
MASTIL_X = -150
TRAVESANOS_MASTIL_X = (MASTIL_X - TRAVESANOS_MASTIL_SEP / 2, MASTIL_X + TRAVESANOS_MASTIL_SEP / 2)
MASTIL_Y = 0
MASTIL_EXT = tubo_rect(120, 120, 4)
MASTIL_INT = tubo_rect(100, 100, 4)
TOPE_MASTIL_SOBRE_PANTALLA = 120  # tapa del mástil interior sobre el borde superior de la pantalla
MASTIL_INT_LARGO = 1700
CAMISA_GIRO = tubo_redondo(168.3, 7.11)  # 6" SCH40, soldada al chasis
ESPIGA_GIRO = tubo_redondo(141.3, 6.55)  # 5" SCH40, soldada al mástil exterior
CAMISA_GIRO_Z = (300, 600)
DISCO_GIRO_DIAM = 320
DISCO_GIRO_ESP = 12
DISCO_GIRO_AGUJEROS = 24  # una posición cada 15°
PASADOR_DIAM = 16  # SAE 1045, pasadores de giro y de altura del mástil
PCD_DISCO_GIRO = 280
WINCHE_CAPACIDAD_KG = 545  # 1200 lb
CABLE_ROTURA_KG = 1900  # 3/16" (5 mm) 7x19 galvanizado
FS_CABLE_MIN = 5.0
FS_WINCHE_MIN = 1.5
SOLAPE_MIN_MASTIL = 500
PLACA_BASE_MASTIL = (420, 300)  # x, y; 12 mm, encajona la camisa entre los travesaños del mástil
Z_MASTIL_EXT_INF = CAMISA_GIRO_Z[1] + 2 * DISCO_GIRO_ESP


def z_tope_mastil_int(z_inf_pantalla: float) -> float:
    return z_inf_pantalla + PANTALLA_ALTO + TOPE_MASTIL_SOBRE_PANTALLA


Z_TOPE_INT_TRANSP = z_tope_mastil_int(PANTALLA_Z_INF_TRANSPORTE)
Z_TOPE_INT_OPER = z_tope_mastil_int(PANTALLA_Z_INF_OPERACION)
CARRERA_MASTIL = Z_TOPE_INT_OPER - Z_TOPE_INT_TRANSP
Z_MASTIL_EXT_SUP = Z_TOPE_INT_TRANSP - 30  # la tapa del interior hace de tope inferior
MASTIL_EXT_LARGO = Z_MASTIL_EXT_SUP - Z_MASTIL_EXT_INF
Z_PASADOR_ALTURA = Z_MASTIL_EXT_SUP - 70
# Posiciones de trabajo: borde inferior de la pantalla en transporte, intermedia y operación
POSICIONES_PANTALLA_Z = (PANTALLA_Z_INF_TRANSPORTE, 1500, PANTALLA_Z_INF_OPERACION)

# --- Bastidor de pantalla (H trasera atornillada al gabinete) -------------
BASTIDOR = tubo_rect(60, 40, 3)
BASTIDOR_SEP_POSTES = 1200
SEPARACION_MASTIL_BASTIDOR = 15
Y_DORSO_PANTALLA = MASTIL_Y + MASTIL_EXT.ancho / 2 + SEPARACION_MASTIL_BASTIDOR + BASTIDOR.ancho
Y_CENTRO_PANTALLA = Y_DORSO_PANTALLA + PANTALLA_PROF / 2
BASTIDOR_PERNOS_POSTE = 4  # M10 por poste hacia el dorso del gabinete
BASTIDOR_LARGO_VIGA = PANTALLA_ANCHO - 200
BASTIDOR_LARGO_POSTE = PANTALLA_ALTO - 100


def agujeros_bastidor_gabinete() -> list[tuple[float, float, str]]:
    """Pernos M10 del bastidor al gabinete: (x, z, ubicación), con el origen en el centro del
    borde inferior de la pantalla y x hacia la derecha mirando el dorso. La Fase 2 los replica."""
    tope = PANTALLA_ALTO + TOPE_MASTIL_SOBRE_PANTALLA
    agujeros = []
    for sx in (-1, 1):
        for i in range(BASTIDOR_PERNOS_POSTE):
            z = tope - BASTIDOR.alto - 150 - i * (BASTIDOR_LARGO_POSTE - 250) / (BASTIDOR_PERNOS_POSTE - 1)
            agujeros.append((sx * BASTIDOR_SEP_POSTES / 2, z, "poste"))
    for sx in (-1, 1):
        agujeros.append((sx * (BASTIDOR_LARGO_VIGA / 2 - 100), tope - BASTIDOR.alto / 2, "viga"))
    return agujeros

# --- Soporte solar (Fase 4 define los paneles) ---------------------------
PANEL_SOLAR_DIM = (1722, 1134, 35)  # largo, ancho, espesor de 1 módulo de ~400 W
PANELES_SOLARES = 2
PANEL_SOLAR_KG = 21.5
SOLAR_ARREGLO_ANCHO = PANEL_SOLAR_DIM[1] * PANELES_SOLARES  # módulos lado a lado
SOLAR_ARREGLO_LARGO = PANEL_SOLAR_DIM[0]
SOLAR_MARCO = tubo_rect(40, 40, 2)
SOLAR_INCLINACION_OPER_GRADOS = 25
SOLAR_ALTURA_SOBRE_TOPE = 120  # del tope del mástil a la cara inferior del arreglo
SOLAR_POSTE = tubo_redondo(60.3, 3.91)  # 2" SCH40, gira dentro de un collarín de 2½"

# --- Cajón de baterías y electrónica (chapa plegada CNC) ----------------------
CAJON_X = (330, 880)  # delante del eje: equilibra la carga en la lanza con el mástil detrás
CAJON_ANCHO = 1100  # 4 baterías de 12 V 200 Ah (522x238x218) en 2x2
CAJON_ALTO = 310
CAJON_CHAPA = 2.0
CAJON_RIEL_Z = Z_CHASIS_SUP + 50  # apoyado sobre rieles de ángulo de 50x50x5
BATERIAS_KG = 100  # LiFePO4 24 V aprox. 400 Ah + BMS (por confirmar en la Fase 4)
ELECTRONICA_KG = 12


@dataclass(frozen=True)
class Pieza:
    codigo: str
    descripcion: str
    perfil: Perfil | None
    largo: float  # mm (0 si es comprada o es chapa)
    cantidad: int
    cg: tuple[float, float, float]  # centro de gravedad de cada unidad (x, y, z)
    kg_unidad: float = 0.0  # se usa cuando perfil es None
    lamina: str = ""
    movil: bool = False  # sube con el mástil interior

    @property
    def kg_total(self) -> float:
        unitario = self.perfil.kg_m * self.largo / 1000 if self.perfil else self.kg_unidad
        return unitario * self.cantidad


def _z_medio_chasis() -> float:
    return (Z_CHASIS_INF + Z_CHASIS_SUP) / 2


def piezas_estructurales() -> list[Pieza]:
    """Piezas de fabricación propia: tubos cortados, planchas y chapa plegada."""
    zc = _z_medio_chasis()
    largo_chasis = CHASIS_X_DEL - CHASIS_X_TRAS
    largo_trav = CHASIS_ANCHO - 2 * LARGUERO.ancho
    x_cm = (CHASIS_X_DEL + CHASIS_X_TRAS) / 2
    y_lanza_base = CHASIS_ANCHO / 2 - LANZA.ancho / 2
    largo_lanza = ((LANZA_X_APICE - CHASIS_X_DEL) ** 2 + y_lanza_base**2) ** 0.5
    x_lanza = (LANZA_X_APICE + CHASIS_X_DEL) / 2
    x_cam_tras = sum(ESTAB_X_TRAS) / 2
    x_cam_del = sum(ESTAB_X_DEL) / 2
    z_cam = Z_CAMISA_SUP - CAMISA_ESTAB.alto / 2
    cajon_largo = CAJON_X[1] - CAJON_X[0]
    cajon_desarrollo = (cajon_largo + 2 * CAJON_ALTO) * (CAJON_ANCHO + 2 * CAJON_ALTO)
    cajon_tapa = (cajon_largo + 60) * (CAJON_ANCHO + 60)
    x_cajon = sum(CAJON_X) / 2

    z_ext = (Z_MASTIL_EXT_INF + Z_MASTIL_EXT_SUP) / 2
    return [
        Pieza("CH-01", "Larguero", LARGUERO, largo_chasis, 2, (x_cm, 0, zc), lamina="L-02"),
        Pieza("CH-02", "Travesaño extremo", TRAVESANO, largo_trav, 2, (x_cm, 0, zc), lamina="L-02"),
        Pieza("CH-03", "Travesaño intermedio", TRAVESANO, largo_trav,
              len(TRAVESANOS_INTERMEDIOS_X),
              (sum(TRAVESANOS_INTERMEDIOS_X) / len(TRAVESANOS_INTERMEDIOS_X), 0, zc), lamina="L-02"),
        Pieza("CH-08", "Travesaño del mástil", TRAVESANO_MASTIL, largo_trav, 2,
              (sum(TRAVESANOS_MASTIL_X) / 2, 0, zc), lamina="L-02"),
        Pieza("CH-04", "Riel del cajón, ángulo 50x50x5", None, 0, 2,
              (x_cajon, 0, Z_CHASIS_SUP + 25), kg_unidad=3.77 * (cajon_largo + 100) / 1000, lamina="L-02"),
        Pieza("CH-05", "Camisa de estabilizador", CAMISA_ESTAB, CHASIS_ANCHO, 4,
              ((x_cam_tras + x_cam_del) / 2, 0, z_cam), lamina="L-07"),
        Pieza("CH-06", "Brazo de estabilizador", BRAZO_ESTAB, BRAZO_ESTAB_LARGO, 4,
              ((x_cam_tras + x_cam_del) / 2, 0, z_cam), lamina="L-07"),
        Pieza("CH-07", "Soporte de guardabarros, Pl. 50x6", planchuela(50, 6), 300, 4,
              (0, 0, Z_CHASIS_SUP), lamina="L-02"),
        Pieza("LA-01", "Brazo de la lanza en A", LANZA, largo_lanza, 2,
              (x_lanza, 0, Z_CHASIS_INF + LANZA.alto / 2), lamina="L-03"),
        Pieza("LA-02", "Plancha del ápice de la lanza, 250x200x8", None, 0, 2,
              (LANZA_X_APICE, 0, Z_CHASIS_INF + 40), kg_unidad=kg_chapa(250, 200, 8), lamina="L-03"),
        Pieza("LA-03", "Cartela de unión lanza-chasis, 150x150x6", None, 0, 4,
              (CHASIS_X_DEL, 0, zc), kg_unidad=kg_chapa(150, 150, 6) / 2, lamina="L-03"),
        Pieza("MA-01", "Camisa de giro (tubo 6\" SCH40)", CAMISA_GIRO, CAMISA_GIRO_Z[1] - CAMISA_GIRO_Z[0], 1,
              (MASTIL_X, MASTIL_Y, sum(CAMISA_GIRO_Z) / 2), lamina="L-04"),
        Pieza("MA-02", "Placas superior e inferior de la base del mástil, 420x300x12", None, 0, 2,
              (MASTIL_X, MASTIL_Y, (Z_CHASIS_SUP + Z_CHASIS_INF) / 2),
              kg_unidad=kg_chapa(PLACA_BASE_MASTIL[0], PLACA_BASE_MASTIL[1], 12), lamina="L-04"),
        Pieza("MA-03", "Brida y disco de giro, Ø320x12", None, 0, 2,
              (MASTIL_X, MASTIL_Y, CAMISA_GIRO_Z[1] + DISCO_GIRO_ESP),
              kg_unidad=kg_chapa(DISCO_GIRO_DIAM, DISCO_GIRO_DIAM, DISCO_GIRO_ESP) * 0.785, lamina="L-04"),
        Pieza("MA-04", "Espiga de giro (tubo 5\" SCH40)", ESPIGA_GIRO, 300, 1,
              (MASTIL_X, MASTIL_Y, CAMISA_GIRO_Z[1] - 150), lamina="L-04"),
        Pieza("MA-05", "Mástil exterior", MASTIL_EXT, MASTIL_EXT_LARGO, 1,
              (MASTIL_X, MASTIL_Y, z_ext), lamina="L-04"),
        Pieza("MA-06", "Mástil interior", MASTIL_INT, MASTIL_INT_LARGO, 1,
              (MASTIL_X, MASTIL_Y, None), lamina="L-04", movil=True),
        Pieza("MA-07", "Cabezal, tapa y voladizo, Pl. 300x260x12", None, 0, 1,
              (MASTIL_X, MASTIL_Y + 80, None), kg_unidad=kg_chapa(300, 260, 12) + 2.0, lamina="L-04", movil=True),
        Pieza("BA-01", "Viga superior del bastidor", BASTIDOR, BASTIDOR_LARGO_VIGA, 1,
              (MASTIL_X, Y_DORSO_PANTALLA - BASTIDOR.ancho / 2, None), lamina="L-05", movil=True),
        Pieza("BA-02", "Poste del bastidor", BASTIDOR, BASTIDOR_LARGO_POSTE, 2,
              (MASTIL_X, Y_DORSO_PANTALLA - BASTIDOR.ancho / 2, None), lamina="L-05", movil=True),
        Pieza("SO-01", "Marco solar: lado largo", SOLAR_MARCO, SOLAR_ARREGLO_ANCHO, 2,
              (MASTIL_X, MASTIL_Y, None), lamina="L-05", movil=True),
        Pieza("SO-03", "Marco solar: lado corto y travesaño", SOLAR_MARCO,
              SOLAR_ARREGLO_LARGO - 2 * SOLAR_MARCO.ancho, 4,
              (MASTIL_X, MASTIL_Y, None), lamina="L-05", movil=True),
        Pieza("SO-02", "Poste giratorio del panel (2\" SCH40)", SOLAR_POSTE, 250, 1,
              (MASTIL_X, MASTIL_Y, None), lamina="L-05", movil=True),
        Pieza("CB-01", f"Cajón, chapa plegada de {CAJON_CHAPA:g} mm", None, 0, 1,
              (x_cajon, 0, CAJON_RIEL_Z + CAJON_ALTO / 2),
              kg_unidad=kg_chapa(*[cajon_desarrollo ** 0.5] * 2, CAJON_CHAPA), lamina="L-06"),
        Pieza("CB-02", f"Tapa del cajón, chapa de {CAJON_CHAPA:g} mm", None, 0, 1,
              (x_cajon, 0, CAJON_RIEL_Z + CAJON_ALTO),
              kg_unidad=kg_chapa(*[cajon_tapa ** 0.5] * 2, CAJON_CHAPA), lamina="L-06"),
    ]


def componentes_comprados() -> list[Pieza]:
    zc = _z_medio_chasis()
    x_cajon = sum(CAJON_X) / 2
    y_rueda = TROCHA / 2
    return [
        Pieza("CO-01", f"Eje de {EJE_CAPACIDAD_KG} kg con ballestas, mazas y frenos de tambor", None, 0, 1,
              (0, 0, Z_EJE + 40), kg_unidad=56),
        Pieza("CO-02", "Rueda 185R14C con aro de acero", None, 0, 2, (0, 0, Z_EJE), kg_unidad=15),
        Pieza("CO-03", "Guardabarros de chapa de 2 mm", None, 0, 2, (0, 0, Z_EJE + 200), kg_unidad=6),
        Pieza("CO-04", "Acoplador de inercia (freno de empuje) A-frame para bola de 2\", 1500 kg, con cable de ruptura", None, 0, 1,
              (LANZA_X_APICE + ENGANCHE_LARGO / 2, 0, Z_ENGANCHE), kg_unidad=14),
        Pieza("CO-05", "Rueda jockey giratoria de 1000 lb", None, 0, 1, (X_RUEDA_JOCKEY, 0, 500), kg_unidad=7),
        Pieza("CO-06", "Gato estabilizador giratorio de 1000 lb, carrera de 250 mm", None, 0, 4,
              ((sum(ESTAB_X_TRAS) + sum(ESTAB_X_DEL)) / 4, 0, 350), kg_unidad=6.5),
        Pieza("CO-07", "Winche manual de 1200 lb con freno automático", None, 0, 1,
              (MASTIL_X, MASTIL_Y - 120, 1100), kg_unidad=5),
        Pieza("CO-08", "Cable de acero galvanizado de 5 mm (7x19), 6 m, con polea de Ø100 y grilletes", None, 0, 1,
              (MASTIL_X, MASTIL_Y, 1700), kg_unidad=2.5),
        Pieza("CO-09", "Luces LED traseras (stop, giro, posición) y conector de 7 pines", None, 0, 1,
              (CHASIS_X_TRAS, 0, zc), kg_unidad=3),
        Pieza("CO-10", "Cadenas de seguridad y grilletes", None, 0, 2, (CHASIS_X_DEL + 900, 0, zc), kg_unidad=1.5),
        Pieza("CO-11", "Bujes y pastillas de UHMW", None, 0, 1, (MASTIL_X, MASTIL_Y, 1500), kg_unidad=1.5),
        Pieza("CO-12", "Tornillería y pasadores SAE 1045", None, 0, 1, (MASTIL_X, 0, 1200), kg_unidad=6),
        Pieza("EQ-01", "Pantalla LED (gabinete completo, Fase 2)", None, 0, 1,
              (MASTIL_X, Y_CENTRO_PANTALLA, None), kg_unidad=PANTALLA_KG, movil=True),
        Pieza("EQ-02", "Módulos solares (Fase 4)", None, 0, PANELES_SOLARES,
              (MASTIL_X, MASTIL_Y, None), kg_unidad=PANEL_SOLAR_KG, movil=True),
        Pieza("EQ-03", "Baterías LiFePO4 + BMS (Fase 4)", None, 0, 1,
              (x_cajon, 0, CAJON_RIEL_Z + 120), kg_unidad=BATERIAS_KG),
        Pieza("EQ-04", "Controlador, MPPT, cableado (Fases 3/4)", None, 0, 1,
              (x_cajon, 0, CAJON_RIEL_Z + 220), kg_unidad=ELECTRONICA_KG),
    ]


def z_movil(codigo: str, z_inf_pantalla: float) -> float:
    """Z del centro de gravedad de una pieza que sube con el mástil."""
    tope = z_tope_mastil_int(z_inf_pantalla)
    return {
        "MA-06": tope - MASTIL_INT_LARGO / 2,
        "MA-07": tope + 6,
        "BA-01": tope - 40,
        "BA-02": z_inf_pantalla + PANTALLA_ALTO / 2,
        "EQ-01": z_inf_pantalla + PANTALLA_ALTO / 2,
        "SO-01": tope + SOLAR_ALTURA_SOBRE_TOPE,
        "SO-03": tope + SOLAR_ALTURA_SOBRE_TOPE,
        "SO-02": tope + 60,
        "EQ-02": tope + SOLAR_ALTURA_SOBRE_TOPE + 20,
    }[codigo]
