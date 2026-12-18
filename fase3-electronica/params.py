"""Única fuente de verdad de la Fase 3: electrónica del letrero.

Dos tarjetas propias y una satélite:
- Módulo LED (320 x 160 mm, 16 x 8 px): drivers de corriente constante y su propio buck.
- Controlador: ESP32-S3, módem LTE Cat-1, GNSS, sensores, antirrobo y telemetría.
- Sensor de luz: OPT3001 en una placa pequeña detrás de la ventana, unida por I2C.

Los datos de la pantalla (paso, matriz, brillo objetivo) vienen de la Fase 2 y se
leen de su params.py para no duplicarlos.
"""
import importlib.util
from pathlib import Path

_F2 = Path(__file__).resolve().parents[1] / "fase2-pantalla" / "params.py"
_spec = importlib.util.spec_from_file_location("params_fase2", _F2)
fase2 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(fase2)

PROYECTO = "LETRERO VMS SOLAR - FASE 3 ELECTRÓNICA"
REVISION = "A"

# --- LED: hoja de datos Cree C5SMF-AJS/AJN (CLD-CT1112.002) ------------------
LED_MPN = "C5SMF-AJS-CU0V0342"  # bin de intensidad U0-V0 (1520-3000 mcd), color A3-A4 (587-593 nm), en cinta
LED_IV_MIN_CD = 1.52  # mínimo garantizado del kit CU0V a 20 mA
LED_IV_TIP_CD = 2.10  # típico de la familia a 20 mA
LED_I_PRUEBA_MA = 20
LED_VF_TIP = 2.1
LED_VF_MAX = 2.6
LED_I_RECOMENDADA_MA = (10, 30)  # nota 1 de la hoja: rango para buena vida útil
# Fig. 4: corriente DC máxima 50 mA hasta ~30 °C y cae linealmente hasta ~5 mA a 95 °C
LED_DERATEO = ((30, 50.0), (95, 5.0))
LED_DECAIMIENTO_CALIENTE = 0.80  # AlInGaP pierde ~20 % de flujo a 60 °C de unión; supuesto conservador
LED_COEF_VF = -0.002  # V/°C, típico de AlInGaP (la hoja no lo da): Vf sube con el frío del altiplano
T_AMBIENTE_MIN = -20  # noche de invierno en el altiplano

# Variantes de montaje sobre la misma PCB (decisión del usuario: diseñar para 4, montar 2)
VARIANTES = {
    "2 LED": {"cadenas_por_pixel": 1, "drivers": 8, "bucks": 1, "rext_ohm": 931},
    "4 LED": {"cadenas_por_pixel": 2, "drivers": 16, "bucks": 2, "rext_ohm": 1000},
}
VARIANTE_PROTOTIPO = "2 LED"
LEDS_POR_CADENA = 2

# --- Driver TLC5926 (TI SLVS677C, igual al TLC5927 sin detección de cortos) -----------------------------------------------
# IOUT = 1.26 V x VG / Rext x 15 x 3^(CM-1); al encender todos los bits de config. = 1: CM=1, VG=127/128
TLC_VREF = 1.26
TLC_VG_DEFECTO = 127 / 128
TLC_RELACION_CM1 = 15
TLC_VO_MIN_V = 0.6  # tabla 7.5: 26 mA con VO = 0.6 V
TLC_VO_MAX_V = 17
TLC_IDD_MA = 18  # VDD 3 V, salidas encendidas, Rext 360-720 Ω (tabla 7.5)
TLC_RTHJA_1CAPA = 99.8  # °C/W, DBQ, JESD51-3 (1 capa); 4 capas JESD51-7: 61 °C/W
# Estimación para la PCB de 2 capas, 2 oz y plano de GND bajo los drivers: entre los dos valores
# de TI. Validar con termografía en el primer prototipo.
TLC_RTHJA_PCB = 80.0
TLC_TJ_MAX = 150
TJ_DISENO_MAX = 125  # margen de 25 °C sobre el absoluto
TLC_CANALES = 16
T_GABINETE_MAX = 60  # interior del gabinete al sol en los llanos, ventana cerrada

# --- Alimentación del módulo: 24 V por columna y un buck por cadena -------------
# Cambio respecto a la Fase 2: se eliminan las fuentes de 6 V; el bus de 24 V
# entra por la bornera y pasa al módulo de arriba por la del otro lado.
BATERIA = {"tipo": "LiFePO4 8S", "v_min": 20.0, "v_nom": 25.6, "v_max": 29.2}
V_BUS_DISENO = (18.0, 32.0)  # rango que deben aceptar las tarjetas, con margen sobre la batería
V_LED = 6.0  # 2 x Vf máx + VO mín = 5.8 V; 6.0 V sale exacto con el divisor 100k/20k
BUCK = {
    "mpn": "LMR33630ADDAR", "i_max_a": 3.0, "vin_max": 36.0, "vfb": 1.0, "fsw_hz": 400e3,
    "rizado_rel": 0.3, "eficiencia": 0.90, "t_on_min_s": 68e-9,
}
RFB_SUPERIOR = 100e3
V_LOGICA = 3.3  # un LDO por grupo de drivers desde su riel de 6 V: TLC5926 (VDD 3-5.5 V) y 74LVC245
I_BUFFER_MA = 10
LDO_MODULO = {"mpn": "AMS1117-3.3", "rthja": 90.0}  # SOT-223 sobre cobre; °C/W
ESPESOR_COBRE_OZ = 1  # capas externas de la PCB de 4 capas estándar de JLCPCB (internas de 0.5 oz)
I_FUSIBLE_MODULO_A = 3.0  # fusible SMD de entrada del módulo
BORNERA_I_MAX_A = 15.0  # bornera de 5.08 mm; confirmar con el modelo comprado
# Franja libre entre dos filas de LED: 20 mm - 2 x (3.0 + 0.9) del racimo, menos 0.3 mm de separación a cada lado
ANCHO_PISTA_BUS_MAX_MM = 11.0
DT_PISTA_C = 20
AWG_COLUMNA = 14  # bus de 24 V de cada columna (de la caja de distribución al módulo inferior)
L_CABLE_COLUMNA_M = 2.5  # ida; la vuelta por GND con la misma sección
CAIDA_MAX_BUS = 0.03
AWG = {14: {"mm2": 2.08, "ohm_km": 8.29, "i_max_a": 15}, 12: {"mm2": 3.31, "ohm_km": 5.21, "i_max_a": 20},
       10: {"mm2": 5.26, "ohm_km": 3.28, "i_max_a": 30}}
FUSIBLES_A = (3, 5, 7.5, 10, 15, 20, 25, 30)  # fusibles de cuchilla tipo ATO
INDUCTORES_UH = (2.2, 3.3, 4.7, 6.8, 10, 15, 22, 33, 47)
E96 = (10.0, 10.2, 10.5, 10.7, 11.0, 11.3, 11.5, 11.8, 12.1, 12.4, 12.7, 13.0, 13.3, 13.7, 14.0, 14.3,
       14.7, 15.0, 15.4, 15.8, 16.2, 16.5, 16.9, 17.4, 17.8, 18.2, 18.7, 19.1, 19.6, 20.0, 20.5, 21.0,
       21.5, 22.1, 22.6, 23.2, 23.7, 24.3, 24.9, 25.5, 26.1, 26.7, 27.4, 28.0, 28.7, 29.4, 30.1, 30.9,
       31.6, 32.4, 33.2, 34.0, 34.8, 35.7, 36.5, 37.4, 38.3, 39.2, 40.2, 41.2, 42.2, 43.2, 44.2, 45.3,
       46.4, 47.5, 48.7, 49.9, 51.1, 52.3, 53.6, 54.9, 56.2, 57.6, 59.0, 60.4, 61.9, 63.4, 64.9, 66.5,
       68.1, 69.8, 71.5, 73.2, 75.0, 76.8, 78.7, 80.6, 82.5, 84.5, 86.6, 88.7, 90.9, 93.1, 95.3, 97.6)

# --- Datos: cadena por columna, pines IDC 2x5 de la Fase 2 ----------------------
IDC_PINES = {1: "CLK", 3: "DAT", 5: "LAT", 7: "OE", 9: "FALLA", 2: "GND", 4: "GND", 6: "GND", 8: "GND", 10: "GND"}
F_RELOJ_HZ = 4e6  # cable plano de ~2 m por columna con buffer en cada módulo
REFRESCO_MIN_HZ = 100  # tiempo de carga de un cuadro completo frente a 10 ms
PWM_OE_HZ = 2_000  # atenuación global por OE: sin parpadeo visible ni en cámaras de vigilancia
PWM_BITS = 12

# --- Controlador ---------------------------------------------------------------
MODEM_VBAT = (3.4, 3.8, 4.2)  # A7670 Hardware Design V1.00, tabla 7
MODEM_I_PICO_A = 2.8
MODEM_C_MIN_UF = 300
MODEM_PWRKEY_MS = 50
MODEM_IO_V = 1.8
V_MODEM = 3.8
C_MODEM_UF = 330 + 3 * 22  # polímero de 330 µF + 3 cerámicos de 22 µF junto a VBAT
V_CONTROL = 3.3

# Consumo de cada bloque (W en el riel de 24 V tras la eficiencia de los buck), media y pico
CONSUMOS_CONTROL = {
    "ESP32-S3 (Wi-Fi apagado, CPU 160 MHz)": (0.25, 0.5),
    "Módem A7670SA (red, registro y datos esporádicos)": (0.35, 10.6),
    "GNSS MAX-M10S (rastreo continuo)": (0.04, 0.1),
    "Sensores, expansor, transceptores RS-485/CAN": (0.10, 0.2),
    "Buffers de las 6 cadenas y LED de estado": (0.10, 0.2),
}
EFICIENCIA_BUCK_CONTROL = 0.85
CORRIENTE_CONTROL_MAX_A = 1.5  # fusible de la tarjeta controladora

# Mapa de pines del ESP32-S3-WROOM-1-N16R8 (GPIO 35-37 los usa la PSRAM octal)
GPIO = {
    "DAT1": 4, "DAT2": 5, "DAT3": 6, "DAT4": 7, "DAT5": 15, "DAT6": 16,
    "CLK": 17, "LAT": 18, "OE": 8,
    "SDA": 1, "SCL": 2, "EXP_INT": 38,
    "MODEM_TX": 39, "MODEM_RX": 40, "MODEM_PWRKEY": 41,
    "GNSS_RX": 47, "GNSS_TX": 48, "GNSS_PPS": 21,
    "RS485_TX": 9, "RS485_RX": 10, "RS485_DE": 11,
    "CAN_TX": 12, "CAN_RX": 13,
    "ALARMA": 14, "AUX": 42, "LED_ESTADO": 46,
    "USB_DM": 19, "USB_DP": 20, "BOOT": 0, "U0TX": 43, "U0RX": 44,
}
GPIO_PROHIBIDOS = {35, 36, 37}  # PSRAM octal del N16R8
GPIO_STRAPPING = {0, 3, 45, 46}

# Expansor TCA9535 (I2C 0x20): entradas lentas y salidas de control
EXPANSOR = {
    "P00": "FALLA1", "P01": "FALLA2", "P02": "FALLA3", "P03": "FALLA4", "P04": "FALLA5", "P05": "FALLA6",
    "P06": "PUERTA_GABINETE", "P07": "PUERTA_CAJON",
    "P10": "MODEM_STATUS", "P11": "ACEL_INT", "P12": "INA_ALERT", "P13": "MODEM_RESET",
    "P14": "MODEM_DTR", "P15": "EXP_GPIO1", "P16": "EXP_GPIO2", "P17": "EXP_GPIO3",
}
I2C_DIRECCIONES = {
    "TCA9535 expansor": 0x20, "LIS3DH acelerómetro": 0x18, "INA226 batería": 0x40,
    "SHT40 gabinete": 0x44, "OPT3001 frontal": 0x45, "OPT3001 trasero": 0x47,
}
# El SHT40-AD1B usa 0x44 fijo; los OPT3001 van en 0x45 (ADDR a VDD) y 0x47 (ADDR a SCL)

SHUNT = {"r_ohm": 0.0005, "i_max_a": 80}  # shunt externo en el negativo de la batería (75 mV / 150 A sobra)
INA226_VSHUNT_MAX_V = 0.08192

# --- PCB del módulo --------------------------------------------------------------
MODULO_MM = fase2.MODULO_MM
MODULO_PX = fase2.MODULO_PX
PASO = fase2.PASO
AGUJEROS_MODULO = fase2.AGUJEROS_MODULO
DIAMETRO_AGUJERO = 4.3
# Racimo de 4 LED por píxel: la cadena A va en diagonal (arriba-izq. y abajo-der.) para que
# con 2 LED el centroide quede en el centro del píxel; la cadena B ocupa la otra diagonal.
RACIMO_DX = 3.5
RACIMO_DY = 3.0
POSICIONES_RACIMO = {
    ("A", 1): (-RACIMO_DX, RACIMO_DY), ("A", 2): (RACIMO_DX, -RACIMO_DY),
    ("B", 1): (RACIMO_DX, RACIMO_DY), ("B", 2): (-RACIMO_DX, -RACIMO_DY),
}
# Las IDC van en la franja libre entre las filas 6-7 (entrada) y 0-1 (salida): centro a ±60 mm.
# La Fase 2 las dibujó a ±58 como medida indicativa.
IDC_ENTRADA_XY = (0, -60)
IDC_SALIDA_XY = (0, 60)
BORNERAS_XY = ((-70, 0), (70, 0))

# Ruteo (Freerouting) y reglas de fabricación: 4 capas JLCPCB, F.Cu LED y señales, In1 GND, In2 +6V_A,
# B.Cu piezas y señales. El +6V_B no cabe en un plano (sus LED se intercalan con los de A en cada píxel):
# va en pistas anchas y luego en un relleno de F.Cu.
PCB_CAPAS = 4
PCB_REGLAS = {"separacion": 0.2, "pista": 0.25, "via": (0.6, 0.3), "margen_plano": 0.5, "taladro_min": 0.2,
              "separacion_min": 0.1,  # mínimo absoluto de JLCPCB; solo lo usan huellas de paso fino (LIS3DH)
              "pista_min": 0.1}  # Freerouting angosta algunas pistas al llegar a un pad; JLCPCB fabrica 0.09 mm en 4 capas
PCB_PLANOS = {"GND": "In1_Cu", "+6V_A": "In2_Cu"}
PCB_RELLENOS = [("+6V_B", "F_Cu"), ("GND", "B_Cu")]
ANCHO_BUS_24V_MM = 10.0
# Ancho en mm por red para el autorruteador; el resto usa PCB_REGLAS["pista"]
PCB_ANCHOS = {"+24V_F": 1.0, "+6V_A": 1.0, "+6V_B": 1.0, "GND": 0.6, "SW_A": 1.5, "SW_B": 1.5,
              "VCC_A": 0.4, "VCC_B": 0.4, "+3V3_A": 0.4, "+3V3_B": 0.4}
FREEROUTING_PASADAS = 100
# PCB ya revisadas a mano en KiCad ("modulo", "controlador", "sensor_luz"): el build no las regenera, solo corre el DRC.
# Cambiar el circuito de una placa congelada obliga a actualizarla en KiCad (Actualizar PCB desde el esquemático).
PCB_CONGELADAS: set[str] = set()

# Tarjeta controladora, 4 capas JLC04161H-7628: prepreg de 0.2104 mm (εr 4.4) entre F.Cu y el plano GND
PREPREG_MM = 0.2104
ER_PREPREG = 4.4
COBRE_EXTERNO_MM = 0.035
Z_RF_OHM = 50.0
# Placa del sensor de luz: 2 capas, OPT3001 al centro de la cara F mirando a la ventana, 2 agujeros M3
SENSOR_MM = (30, 20)
PCB_PLANOS_CONTROLADOR = {"GND": "In1_Cu", "+3V3": "In2_Cu"}
PCB_RELLENOS_CONTROLADOR = [("GND", "F_Cu"), ("GND", "B_Cu")]
# Corrientes: batería y 24 V hasta 2 A (fusible F1), sirena/baliza 1.5 A (F2), módem 2 A en ráfagas (A7670, 3.8 V)
PCB_ANCHOS_CONTROLADOR = {"+BAT": 1.0, "+BAT_F": 1.0, "+24V": 1.0, "+24V_SAL": 1.0, "CARGA_2": 0.8, "CARGA_3": 0.8,
                          "+3V8": 1.5, "SW_3V8": 1.0, "SW_3V3": 1.0, "SHUNT+": 0.4, "SHUNT-": 0.4,
                          # 50 Ω (ver calc/potencia.py); el ruteo de estas tres se revisa a mano en KiCad
                          "RF_LTE": 0.35, "RF_LTE_MOD": 0.35, "RF_GNSS": 0.35,
                          # I2C angosto: sale de pads de 0.3 mm (SHT40 con zona de exclusión, TSSOP de 0.5 mm)
                          "SDA": 0.15, "SCL": 0.15}

# --- Tarjeta controladora -------------------------------------------------------
CONTROLADOR_MM = (160, 100)
CADENAS = fase2.MODULOS[0]
MODULOS_POR_CADENA = fase2.MODULOS[1]
