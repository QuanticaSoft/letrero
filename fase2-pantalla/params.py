"""Única fuente de verdad de la Fase 2: pantalla LED ámbar P20.

Coordenadas de la pantalla (mm): origen en el centro de la cara frontal,
X hacia la derecha (vista de frente), Y hacia arriba y Z hacia el observador.
Los píxeles se numeran desde la esquina superior izquierda: fila 0, columna 0.
"""
# --- Envolvente fijada por la Fase 1 (no cambiar sin revisar la chata) ------
GABINETE_ANCHO = 2200
GABINETE_ALTO = 1300
GABINETE_PROF = 150
# calc/acople_fase1.py compara estas medidas y el peso con los parámetros de la chata.

# --- Paso y módulo (P20, módulo normalizado de 320 x 160 mm) ----------------
PASO = 20.0
MODULO_PX = (16, 8)  # columnas, filas
MODULO_MM = (MODULO_PX[0] * PASO, MODULO_PX[1] * PASO)
MODULOS = (6, 7)  # columnas, filas de módulos
MATRIZ = (MODULOS[0] * MODULO_PX[0], MODULOS[1] * MODULO_PX[1])  # 96 x 56 px
AREA_ACTIVA = (MODULOS[0] * MODULO_MM[0], MODULOS[1] * MODULO_MM[1])
PIXELES = MATRIZ[0] * MATRIZ[1]
LEDS_POR_PIXEL = 2  # redundancia: si falla un LED, el píxel sigue encendido a media intensidad

# --- Norma de altura de letra (MUTCD, a falta de norma boliviana para VMS) ---
LETRA_MIN_URBANA_MM = 305  # 12", vías de menos de 72 km/h
LETRA_MIN_CARRETERA_MM = 457  # 18", vías de 72 km/h o más
DISTANCIA_LECTURA_MIN_M = 190  # manual argentino de señalización transitoria, como referencia regional
LEGIBILIDAD_FHWA_M_POR_MM = 12.2 / 25.4  # 40 ft por pulgada de altura de letra
LEGIBILIDAD_DANESA_M_POR_MM = 7 / 10  # 7 m por cm de altura de letra (estudio danés sobre VMS de LED)
TIEMPO_LECTURA_MIN_S = 4.0  # por fase de mensaje
RELACION_ANCHO_ALTO_ABC = 1 / 1.4  # tipografía del manual boliviano para señales fijas

# Fuentes de matriz: (filas, columnas, trazo en px, separación entre caracteres, interlínea)
FUENTE_URBANA = {"nombre": "urbana", "filas": 16, "columnas": 10, "trazo": 2, "espacio": 2, "interlinea": 3,
                 "lineas": 3, "v_max_kmh": 70}
FUENTE_CARRETERA = {"nombre": "carretera", "filas": 23, "columnas": 14, "trazo": 3, "espacio": 2,
                    "interlinea": 6, "lineas": 2, "v_max_kmh": 110}

# --- Óptica y brillo -----------------------------------------------------
# Objetivo de diseño en eje, del orden de la clase de luminancia más alta de EN 12966.
# Verificar contra la tabla de la norma cuando se adquiera.
LUMINANCIA_OBJETIVO_CD_M2 = 12_000
TRANSMISION_POLICARBONATO = 0.88
LED_LONGITUD_ONDA_NM = 590
LED_INTENSIDAD_NOMINAL_CD = 3.0  # LED ovalado de 5 mm AlInGaP ámbar a la corriente nominal (Fase 3 elige la referencia)
LED_CORRIENTE_NOMINAL_MA = 20
LED_VF = 2.1
LED_VF_MAX = 2.5
CAIDA_DRIVER_V = 0.6  # tensión mínima del sumidero de corriente constante
# 2 x Vf máx + caída del driver = 5.6 V: con 5 V los LED de Vf alto quedarían apagados o tenues
TENSION_LED_V = 6.0
EFICIENCIA_CONVERTIDOR = 0.90  # DC-DC de 24 V de batería a 6 V
# Niveles de atenuación según la fotocelda: (nombre, horas/día, fracción del brillo máximo)
PERFIL_BRILLO = [
    ("Día soleado", 6.0, 1.00),
    ("Día nublado o mañana y tarde", 5.0, 0.50),
    ("Crepúsculo", 1.0, 0.15),
    ("Noche", 12.0, 0.04),
]
CONSUMO_CONTROL_W = 8.0  # controlador, módem 4G, GPS y sensores, permanente (la Fase 3 lo afina)

# --- Gabinete -----------------------------------------------------------------
BORDE_LATERAL = (GABINETE_ANCHO - AREA_ACTIVA[0]) / 2
BORDE_VERTICAL = (GABINETE_ALTO - AREA_ACTIVA[1]) / 2
ESPESOR_POLICARBONATO = 4.0
# Apilado en profundidad desde la cara exterior del dorso (mm). La ventana cierra el frente.
APILADO = [
    ("Chapa trasera de aluminio", 2.0),
    ("Refuerzo vertical 40x40x2", 40.0),
    ("Riel C 30x15x2", 15.0),
    ("Bandeja trasera del módulo (drivers)", 25.0),
    ("PCB FR4", 1.6),
    ("LED ovalado de 5 mm", 9.0),
    ("Visera de la máscara", 8.0),
]
LABIO_MARCO = 4.0  # ángulo del marco + burlete delante del policarbonato
HOLGURA_MIN_VENTANA = 10.0  # entre la visera y la ventana deformada por el viento
E_POLICARBONATO = 2300  # MPa
TENSION_ADM_POLICARBONATO = 20  # MPa (resistencia a la tracción ~60 MPa, con factor 3 por envejecimiento UV)
MONTANTE_ANCHO = 8  # pletina de aluminio en cada unión de columnas de módulos
MONTANTE_PROF = 25
FY_ALUMINIO_6063_T5 = 145
V_VIENTO_DISENO_KMH = 100  # el viento extremo de la Fase 1
DENSIDAD_AIRE = 1.225
FACTOR_SEGURIDAD = 1.67

ESPESOR_CHAPA_AL = 2.0
DENSIDAD_AL = 2.7e-6  # kg/mm³
DENSIDAD_PC = 1.2e-6
MASA_MODULO_KG = 0.50  # PCB FR4 de 1.6 mm, 256 LED, máscara con viseras y tornillería
MASA_FUENTE_KG = 0.6
MASA_CONTROLADOR_KG = 1.5
MASA_CABLEADO_KG = 4.0
MASA_HERRAJES_KG = 4.0  # bisagras, amortiguadores a gas, cerraduras, burletes
REFUERZO = {"ancho": 40, "prof": 40, "espesor": 2}
REFUERZOS_X = (-600, -200, 200, 600)  # los de ±600 reciben los pernos de los postes del bastidor de la Fase 1
# Orejas del techo: pletina en el plano del dorso que sube hasta el perno de la viga del bastidor
# y sirve también para izar la pantalla. Su alto sale de la Fase 1 (calc/acople_fase1.py).
OREJA = {"ancho": 80, "espesor": 8, "solape": 60}
M10_AS_MM2 = 58.0
FU_PERNO_8_8 = 800


MARGEN_FUENTES = 1.15  # las fuentes no deben trabajar a plena carga continua en el gabinete caliente
# Una fuente y una cadena de datos por columna de 7 módulos: si falla una, el resto de la pantalla sigue
POTENCIA_FUENTE_W = 150
FUENTES = MODULOS[0]
CADENAS_DATOS = MODULOS[0]


def y_ventana() -> tuple[float, float]:
    """Caras trasera y frontal del policarbonato, medidas desde el dorso."""
    frente = GABINETE_PROF - LABIO_MARCO
    return frente - ESPESOR_POLICARBONATO, frente


def profundidad(hasta: str) -> float:
    """Profundidad acumulada desde el dorso hasta la cara frontal de la capa `hasta`."""
    total = 0.0
    for nombre, espesor in APILADO:
        total += espesor
        if nombre == hasta:
            return total
    raise KeyError(hasta)
