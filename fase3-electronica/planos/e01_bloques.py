"""E-01: diagrama de bloques del sistema eléctrico y electrónico."""
from planos.comun import caja, flecha, nueva, p

def lamina(calc: dict):
    l = nueva("E-01", "Diagrama de bloques")
    led = calc["LED y drivers"][0]["variantes"]
    pot = calc["Alimentación"][0]

    caja(l, 25, 222, 52, 40, "BATERÍA", ["LiFePO4 8S, 25.6 V nom.", "20-29.2 V (BMS)", "Fase 4: capacidad",
                                         "y regulador solar"])
    caja(l, 25, 175, 52, 36, "PANEL + MPPT", ["Regulador con RS-485", "(Modbus, p. ej. Epever)", "Fase 4"])
    caja(l, 90, 222, 50, 40, "CAJA DE 24 V", ["Shunt 0.5 mΩ (INA226)", "Fusible por columna:",
                                              f"  {pot['columnas']['4 LED']['fusible_a']:g} A (4 LED) / "
                                              f"{pot['columnas']['2 LED']['fusible_a']:g} A (2 LED)",
                                              "Fusible del controlador"])
    flecha(l, [(77, 245), (90, 245)], "24 V")
    flecha(l, [(51, 211), (51, 222)])

    # Controlador
    x0, y0 = 25, 18
    l.rect(x0, y0, 190, 150, "DETALLE")
    l.texto(x0 + 2, y0 + 145, "TARJETA CONTROLADORA (esquemático: salida/kicad/controlador)", 2.6)
    caja(l, 30, 125, 55, 33, "ENTRADA", ["Fusible 2 A, SS34 contra", "inversión, TVS SMBJ30A",
                                         "Buck 3.8 V / 3 A (módem)", "Buck 3.3 V / 3 A (lógica)"])
    caja(l, 95, 115, 50, 43, "ESP32-S3-WROOM-1", ["N16R8, 240 MHz", "USB-C programación", "LEDC: PWM de OE",
                                                   "LCD_CAM: 6 DAT en", "paralelo + CLK"])
    caja(l, 155, 125, 55, 33, "MÓDEM A7670SA", ["LTE Cat-1, nano-SIM", "UART 1.8 V vía", "SN74AVC4T245",
                                                 "Antena U.FL externa"])
    caja(l, 155, 85, 55, 32, "GNSS MAX-M10S", ["UART + PPS", "Antena activa U.FL", "(geocerca, hora)"])
    caja(l, 30, 70, 55, 47, "BUS I2C", ["TCA9535 expansor (0x20)", "LIS3DH acelerómetro", "SHT40 gabinete",
                                        "INA226 batería", "2x OPT3001 (satélites)"])
    caja(l, 95, 70, 50, 37, "BUSES DE CAMPO", ["SP3485: RS-485 al MPPT", "SN65HVD230: CAN al BMS",
                                               "Terminación 120 Ω", "con puente"])
    caja(l, 155, 45, 55, 32, "ANTIRROBO / SALIDAS", ["Puertas gabinete y cajón", "Sirena y baliza 24 V",
                                                     "(MOSFET + rueda libre)", "Puerto de expansión 2x5"])
    caja(l, 30, 23, 115, 40, "6 SALIDAS DE CADENA (IDC 2x5)", [
        "3 x 74LVC245 + 33 Ω: una copia de CLK, LAT y OE por cable",
        "FALLA de cada columna (PG de los buck) al expansor",
        f"Reloj {p.F_RELOJ_HZ / 1e6:g} MHz; PWM de OE {p.PWM_OE_HZ} Hz / {p.PWM_BITS} bits",
    ])
    flecha(l, [(85, 140), (95, 140)])
    flecha(l, [(145, 140), (155, 140)], doble=True)
    flecha(l, [(145, 100), (155, 100)], doble=True)
    flecha(l, [(95, 80), (85, 80)], "I2C", doble=True)
    flecha(l, [(120, 115), (120, 107)], doble=True)
    flecha(l, [(95, 122), (92, 122), (92, 63)])
    flecha(l, [(145, 118), (150, 118), (150, 61), (155, 61)], doble=True)
    flecha(l, [(115, 222), (115, 172), (70, 172), (70, 158)], "24 V")
    flecha(l, [(77, 185), (88, 185), (88, 75), (95, 75)], "RS-485", doble=True)

    # Columnas de módulos
    caja(l, 228, 222, 180, 40, f"PANTALLA: {p.CADENAS} COLUMNAS x {p.MODULOS_POR_CADENA} MÓDULOS", [
        "Cada columna: bus de 24 V (entra abajo, sube por las borneras) y una cadena de datos",
        f"Pico con todo encendido: {led['2 LED']['p_pico_w']:.0f} W (2 LED) / {led['4 LED']['p_pico_w']:.0f} W (4 LED)",
        f"Corriente de columna a 20 V: {pot['columnas']['2 LED']['i_columna_a']:.1f} A / "
        f"{pot['columnas']['4 LED']['i_columna_a']:.1f} A, cable AWG {pot['columnas']['4 LED']['awg']}",
    ])
    flecha(l, [(140, 250), (228, 250)], "24 V x6")
    flecha(l, [(145, 35), (222, 35), (222, 215), (300, 215), (300, 222)], "datos x6")

    caja(l, 228, 76, 180, 129, "MÓDULO LED 320 x 160 (esquemático: salida/kicad/modulo)")
    caja(l, 233, 165, 50, 26, "ENTRADA 24 V", ["2 borneras en paralelo", "Fusible 3 A, TVS SMAJ30A",
                                               "47 µF"])
    caja(l, 293, 160, 55, 31, "GRUPO A (siempre)", ["Buck LMR33630 → 6.0 V", "LDO 3.3 V lógica",
                                                     "8 x TLC5927 (una por fila)", "128 cadenas de 2 LED"])
    caja(l, 293, 115, 55, 35, "GRUPO B (variante 4 LED)", ["Igual que el grupo A", "No se monta en el",
                                                             "prototipo: R301 cierra", "la cadena de datos"],
         capa="OCULTO")
    caja(l, 233, 115, 50, 40, "BUFFER 74LVC245", ["Regenera CLK, LAT, OE", "para drivers y salida",
                                                  "DAT entra a A fila 7", "SDO final sale arriba"])
    caja(l, 233, 80, 170, 30, "CÁLCULO (variante 2 LED / 4 LED)", [
        f"Corriente por cadena: {led['2 LED']['corriente_ma']:.1f} / {led['4 LED']['corriente_ma']:.1f} mA "
        f"(Rext {led['2 LED']['rext_ohm']} / {led['4 LED']['rext_ohm']} Ω)",
        f"Luminancia garantizada: {led['2 LED']['luminancia_min']:.0f} / {led['4 LED']['luminancia_min']:.0f} cd/m² "
        f"(típica {led['2 LED']['luminancia_tip']:.0f} / {led['4 LED']['luminancia_tip']:.0f})",
        f"Potencia del módulo al 100 %: {led['2 LED']['p_modulo_w']:.1f} / {led['4 LED']['p_modulo_w']:.1f} W",
        f"Tj del TLC5927 a {p.T_GABINETE_MAX} °C de gabinete: {led['2 LED']['tj_driver_c']:.0f} / "
        f"{led['4 LED']['tj_driver_c']:.0f} °C",
    ])
    flecha(l, [(283, 178), (293, 178)], "24 V")
    flecha(l, [(283, 135), (293, 175)])
    flecha(l, [(320, 160), (320, 150)], "datos")
    l.notas(228, 69, [
        "NOTAS",
        "1. Diagrama sin escala. Pines y redes: netlist de SKiDL en salida/kicad/.",
        "2. La PCB del módulo se diseña para 4 LED por píxel; el prototipo monta 2 (grupo A).",
        "3. Radar y cámara: fuera del alcance; quedan el puerto de expansión y el CAN.",
    ], alto=2.0)
    return l
