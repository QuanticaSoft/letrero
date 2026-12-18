"""Tarjeta controladora: ESP32-S3, módem LTE A7670SA, GNSS MAX-M10S, salidas de las 6 cadenas,
sensores del gabinete, telemetría de la batería (INA226), RS-485 (MPPT), CAN (BMS) y antirrobo.

`junto_a` marca al lado de qué pieza va cada pasivo en la PCB.
"""
from skidl import Net, subcircuit

import params as p
from circuitos.base import bandera, junto_a, pasivo, pieza, sin_conexion


def pin(parte, nombre: str):
    """Pin por nombre exacto (SKiDL interpreta los nombres como expresiones regulares)."""
    for x in parte.pins:
        if x.name == nombre:
            return x
    raise KeyError(f"{parte.name} no tiene el pin {nombre}")


def desacople(riel, gnd, *valores):
    for v in valores:
        huella = {"10uF": "Capacitor_SMD:C_0805_2012Metric", "22uF": "Capacitor_SMD:C_1206_3216Metric"}.get(v)
        c = pasivo("C", v, huella)
        c[1, 2] += riel, gnd


def pull(red, riel, valor="10k"):
    r = pasivo("R", valor)
    r[1, 2] += riel, red


@subcircuit
def entrada(r):
    """Batería → fusible → Schottky contra inversión → TVS. El shunt del INA226 va en el cable principal."""
    j = pieza("BORNERA2")
    j.ref = "J1"
    bat = Net("+BAT")
    j[1, 2] += bat, r["gnd"]
    with junto_a("D1"):
        f = pasivo("F", "2A", nota="fusible rápido 63 V")
        f.ref = "F1"
        tras_fusible = Net("+BAT_F")
        f[1, 2] += bat, tras_fusible
        d = pieza("SS34")
        d.ref = "D1"
        d["A"] += tras_fusible
        d["K"] += r["v24"]
        tvs = pieza("SMBJ30A")
        tvs.ref = "D2"
        tvs[1, 2] += r["v24"], r["gnd"]
        bulk = pasivo("CP", "100uF/50V")
        bulk[1, 2] += r["v24"], r["gnd"]
        # Salidas de 24 V para la sirena, la baliza y el puerto de expansión, con su propio fusible
        f2 = pasivo("F", "1.5A", nota="protege las salidas de 24 V")
        f2.ref = "F2"
        f2[1, 2] += r["v24"], r["v24_sal"]


@subcircuit
def buck(nombre, ref, vin, gnd, vout, rfbb, bobina, cout):
    u = pieza("LMR33630")
    u.ref = ref
    sw, boot, fb, vcc = Net(f"SW_{nombre}"), Net(f"BOOT_{nombre}"), Net(f"FB_{nombre}"), Net(f"VCC_{nombre}")
    u[2, 3] += vin, vin
    u[1, 9] += gnd, gnd
    u[5, 6, 7, 8] += fb, vcc, boot, sw
    with junto_a(ref):
        for valor, huella in (("10uF/50V", "Capacitor_SMD:C_1210_3225Metric"), ("100nF/50V", None)):
            c = pasivo("C", valor, huella)
            c[1, 2] += vin, gnd
        cvcc = pasivo("C", "1uF")
        cvcc[1, 2] += vcc, gnd
        cboot = pasivo("C", "100nF")
        cboot[1, 2] += boot, sw
        sin_conexion(u, "PG")
        l = pasivo("L", bobina)
        l[1, 2] += sw, vout
        rt, rb = pasivo("R", "100k"), pasivo("R", rfbb)
        rt[1, 2] += vout, fb
        rb[1, 2] += fb, gnd
        for valor in cout:
            c = pasivo("CP_POLIMERO", valor) if "330" in valor else pasivo("C", valor, "Capacitor_SMD:C_1206_3216Metric")
            c[1, 2] += vout, gnd


@subcircuit
def mcu(r, s):
    u = pieza("ESP32S3")
    u.ref = "U1"
    r["v33"] += pin(u, "3V3")
    for x in u.pins:
        if x.name == "GND":
            x += r["gnd"]
    with junto_a("U1"):
        desacople(r["v33"], r["gnd"], "22uF", "10uF", "100nF")
        en = Net("EN")
        en += pin(u, "EN")
        pull(en, r["v33"])
        c = pasivo("C", "1uF")
        c[1, 2] += en, r["gnd"]
        for nombre, gpio in p.GPIO.items():
            if nombre in ("USB_DM", "USB_DP", "U0TX", "U0RX"):
                continue
            s[nombre] += pin(u, f"IO{gpio}")
        pull(s["BOOT"], r["v33"])
        boton = pieza("PULSADOR")
        boton.ref = "SW1"
        boton[1, 2] += s["BOOT"], r["gnd"]
        reset = pieza("PULSADOR")
        reset.ref = "SW2"
        reset[1, 2] += en, r["gnd"]
        led = pasivo("LED_SMD", "verde")
        rled = pasivo("R", "1k")
        rled[1, 2] += s["LED_ESTADO"], led["A"]
        led["K"] += r["gnd"]

    # USB nativo del ESP32-S3 para programar y depurar; la tarjeta no se alimenta del USB
    usb = pieza("USBC")
    usb.ref = "J2"
    dp, dm, vbus = Net("USB_DP"), Net("USB_DM"), Net("VBUS_USB")
    for n in ("A6", "B6"):
        usb[n] += dp
    for n in ("A7", "B7"):
        usb[n] += dm
    for n in ("A4", "A9", "B4", "B9"):
        usb[n] += vbus
    for n in ("A1", "A12", "B1", "B12", "SH"):
        usb[n] += r["gnd"]
    for n in ("A5", "B5"):
        with junto_a("J2"):
            rcc = pasivo("R", "5.1k")
            rcc[1, 2] += usb[n], r["gnd"]
    esd = pieza("USBLC6")
    esd.ref = "U16"
    esd[1, 6] += dp, dp
    esd[3, 4] += dm, dm
    esd[2] += r["gnd"]
    esd[5] += vbus
    dp += pin(u, "USB_D+")
    dm += pin(u, "USB_D-")
    sin_conexion(u, "IO3", "IO45", "IO35", "IO36", "IO37")  # 35-37: PSRAM octal
    sin_conexion(usb, "A8", "B8")
    consola = pieza("PIN1x4")
    consola.ref = "J3"
    consola[1, 2, 3, 4] += r["v33"], pin(u, "TXD0"), pin(u, "RXD0"), r["gnd"]


@subcircuit
def cadenas(r, s):
    """3 x 74LVC245: una copia de CLK, LAT y OE por cable, más los 6 DAT. Serie de 33 Ω en cada salida."""
    destinos = [(s[f"DAT{i}"], f"DAT{i}") for i in range(1, 7)]
    destinos += [(s["CLK"], f"CLK{i}") for i in range(1, 7)]
    destinos += [(s["LAT"], f"LAT{i}") for i in range(1, 7)]
    destinos += [(s["OE"], f"OE{i}") for i in range(1, 7)]
    salidas = {}
    for b in range(3):
        u = pieza("LVC245")
        u.ref = f"U{10 + b}"
        u[20] += r["v33"]
        u[1] += r["v33"]
        u[10, 19] += r["gnd"], r["gnd"]
        with junto_a(f"U{10 + b}"):
            desacople(r["v33"], r["gnd"], "100nF")
            for i in range(8):
                origen, nombre = destinos[8 * b + i]
                u[2 + i] += origen
                interna = Net(f"{nombre}_B")
                u[18 - i] += interna
                rs = pasivo("R", "33")
                salidas[nombre] = Net(f"{nombre}_SAL")
                rs[1, 2] += interna, salidas[nombre]
    with junto_a("U12"):
        pull(s["OE"], r["v33"])  # pantalla apagada mientras el ESP32 arranca
    for k in range(1, 7):
        j = pieza("IDC2x5")
        j.ref = f"J{10 + k}"
        falla = s[f"FALLA{k}"]
        with junto_a(f"J{10 + k}"):
            pull(falla, r["v33"])
        for numero, señal in p.IDC_PINES.items():
            j[numero] += r["gnd"] if señal == "GND" else falla if señal == "FALLA" else salidas[f"{señal}{k}"]


@subcircuit
def modem(r, s):
    u = pieza("A7670SA")
    u.ref = "U2"
    for x in u.pins:
        if x.name == "VBAT":
            x += r["v38"]
        elif x.name == "GND":
            x += r["gnd"]
    with junto_a("U2"):
        desacople(r["v38"], r["gnd"], "100nF", "100nF")
        v18 = Net("+1V8_MODEM")
        v18 += pin(u, "VDD_1V8")
        desacople(v18, r["gnd"], "1uF")

        # PWRKEY y RESET tienen pull-up interno a VBAT: se bajan con un N-MOSFET
        for nombre_pin, control in (("PWRKEY", s["MODEM_PWRKEY"]), ("RESET", s["MODEM_RESET"])):
            q = pieza("2N7002")
            q["D"] += pin(u, nombre_pin)
            q["S"] += r["gnd"]
            rg = pasivo("R", "1k")
            rg[1, 2] += control, q["G"]
            rpd = pasivo("R", "100k")
            rpd[1, 2] += q["G"], r["gnd"]

    # UART a 1.8 V: traductor SN74AVC4T245 (lado A = 1.8 V del módem, lado B = 3.3 V)
    t = pieza("AVC4T245")
    t.ref = "U13"
    t[1] += v18
    t[16] += r["v33"]
    t[8, 9] += r["gnd"], r["gnd"]
    t[14, 15] += r["gnd"], r["gnd"]
    t[2] += v18  # grupo 1: A → B (del módem al ESP32)
    t[3] += r["gnd"]  # grupo 2: B → A (del ESP32 al módem)
    with junto_a("U13"):
        desacople(v18, r["gnd"], "100nF")
        desacople(r["v33"], r["gnd"], "100nF")
    t[4] += pin(u, "TXD")
    t[13] += s["MODEM_RX"]
    t[5] += pin(u, "STATUS")
    t[12] += s["MODEM_STATUS"]
    t[11] += s["MODEM_TX"]
    t[6] += pin(u, "RXD")
    t[10] += s["MODEM_DTR"]
    t[7] += pin(u, "DTR")

    # Sin control de flujo; USB_BOOT y SIM_DET quedan libres (hoja de diseño del A7670, 2.2)
    sin_conexion(u, "RTS", "CTS", "RI", "USB_BOOT", "SIM_DET")
    sim = pieza("SIM")
    sim.ref = "J4"
    sin_conexion(sim, "VPP")
    sim_vdd = Net("SIM_VDD")
    sim_vdd += pin(u, "SIM_VDD")
    sim["VCC"] += sim_vdd
    sim["GND"] += r["gnd"]
    with junto_a("J4"):
        desacople(sim_vdd, r["gnd"], "100nF")
        for nombre_mod, nombre_sim in (("SIM_DATA", "I/O"), ("SIM_CLK", "CLK"), ("SIM_RST", "RST")):
            rs = pasivo("R", "22")
            rs[1, 2] += pin(u, nombre_mod), sim[nombre_sim]

    ant = pieza("UFL")
    ant.ref = "J5"
    ant["Ext"] += r["gnd"]
    # Red π para ajustar la antena LTE: 0 Ω en serie y los dos condensadores sin montar
    rf = Net("RF_LTE")
    with junto_a("J5"):
        serie = pasivo("R", "0")
        rf_modulo = Net("RF_LTE_MOD")
        rf_modulo += pin(u, "RF_ANT")
        serie[1, 2] += rf_modulo, rf
        ant["In"] += rf
        for red in (rf_modulo, rf):
            c = pasivo("C", "DNP", dnp=True, nota="ajuste de la red π de antena")
            c[1, 2] += red, r["gnd"]

    # LED de red: NETLIGHT es de 1.8 V, enciende el LED con un N-MOSFET
    with junto_a("U2"):
        q = pieza("2N7002")
        q["G"] += pin(u, "NETLIGHT")
        q["S"] += r["gnd"]
        led, rled = pasivo("LED_SMD", "azul"), pasivo("R", "1k")
        rled[1, 2] += r["v33"], led["A"]
        led["K"] += q["D"]

    # USB del módem a una tira para actualizar su firmware
    usb = pieza("PIN1x4")
    usb.ref = "J6"
    usb[1, 2, 3, 4] += pin(u, "VBUS"), pin(u, "USB_DM"), pin(u, "USB_DP"), r["gnd"]


@subcircuit
def gnss(r, s):
    u = pieza("MAXM10S")
    u.ref = "U3"
    for nombre in ("VCC", "VCC_IO", "V_BCKP"):
        r["v33"] += pin(u, nombre)
    for x in u.pins:
        if x.name == "GND":
            x += r["gnd"]
    with junto_a("U3"):
        desacople(r["v33"], r["gnd"], "10uF", "100nF")
        s["GNSS_RX"] += pin(u, "TXD")
        s["GNSS_TX"] += pin(u, "RXD")
        s["GNSS_PPS"] += pin(u, "TIMEPULSE")
        ant = pieza("UFL")
        ant.ref = "J7"
        ant["Ext"] += r["gnd"]
        rf = Net("RF_GNSS")
        ant["In"] += rf
        rf += pin(u, "RF_IN")
        # Alimentación de la antena activa por el coaxial desde VCC_RF (ver integración del MAX-M10S)
        rb = pasivo("R", "10", nota="limita la corriente si el coaxial se cortocircuita")
        lb = pasivo("L", "27nH", "Inductor_SMD:L_0402_1005Metric")
        medio = Net("BIAS_GNSS")
        rb[1, 2] += pin(u, "VCC_RF"), medio
        # VIO_SEL abierto = E/S a 3.3 V; SAFEBOOT, RESET y EXTINT abiertos (verificar con la guía de integración)
        sin_conexion(u, "LNA_EN", "VIO_SEL", "SDA", "SCL", "~{SAFEBOOT}", "~{RESET}", "EXTINT")
        lb[1, 2] += medio, rf


@subcircuit
def sensores(r, s):
    for red in (s["SDA"], s["SCL"]):
        with junto_a("U4"):
            pull(red, r["v33"], "4.7k")

    exp = pieza("TCA9535")
    exp.ref = "U4"
    r["v33"] += pin(exp, "VCC")
    r["gnd"] += pin(exp, "GND")
    for a in ("A0", "A1", "A2"):
        r["gnd"] += pin(exp, a)
    s["SDA"] += pin(exp, "SDA")
    s["SCL"] += pin(exp, "SCL")
    s["EXP_INT"] += pin(exp, "~{INT}")
    with junto_a("U4"):
        pull(s["EXP_INT"], r["v33"])
        desacople(r["v33"], r["gnd"], "100nF")
    for puerto, señal in p.EXPANSOR.items():
        s[señal] += pin(exp, puerto)

    acel = pieza("LIS3DH")
    acel.ref = "U5"
    for nombre in ("VDD", "VDD_IO", "CS"):
        r["v33"] += pin(acel, nombre)  # CS alto: modo I2C
    for x in acel.pins:
        if x.name == "GND":
            x += r["gnd"]
    with junto_a("U5"):
        rsa0 = pasivo("R", "10k")  # SA0 = 0 → 0x18
        rsa0[1, 2] += pin(acel, "SDO"), r["gnd"]
        s["SCL"] += pin(acel, "SPC")
        s["SDA"] += pin(acel, "SDI")
        s["ACEL_INT"] += pin(acel, "INT1")
        sin_conexion(acel, "ADC1", "ADC2", "ADC3", "INT2", "NC")
        desacople(r["v33"], r["gnd"], "100nF")

    th = pieza("SHT40")
    th.ref = "U6"
    r["v33"] += pin(th, "VDD")
    r["gnd"] += pin(th, "VSS")
    s["SDA"] += pin(th, "SDA")
    s["SCL"] += pin(th, "SCL")
    with junto_a("U6"):
        desacople(r["v33"], r["gnd"], "100nF")

    ina = pieza("INA226")
    ina.ref = "U7"
    r["v33"] += pin(ina, "VS")
    r["gnd"] += pin(ina, "GND")
    r["gnd"] += pin(ina, "A0")
    r["gnd"] += pin(ina, "A1")  # 0x40
    s["SDA"] += pin(ina, "SDA")
    s["SCL"] += pin(ina, "SCL")
    s["INA_ALERT"] += pin(ina, "~{Alert}")
    with junto_a("U7"):
        pull(s["INA_ALERT"], r["v33"])
        desacople(r["v33"], r["gnd"], "100nF")
    shunt = pieza("BORNERA3")
    shunt.ref = "J8"  # 1: lado batería del shunt, 2: lado carga, 3: positivo del bus
    sh_mas, sh_menos, vbus = Net("SHUNT+"), Net("SHUNT-"), Net("VBUS_BAT")
    shunt[1, 2, 3] += sh_mas, sh_menos, vbus
    filtro_mas, filtro_menos = Net("INA_IN+"), Net("INA_IN-")
    with junto_a("U7"):
        for red, filtrada in ((sh_mas, filtro_mas), (sh_menos, filtro_menos)):
            rf = pasivo("R", "10", nota="filtro del shunt (INA226, 8.2)")
            rf[1, 2] += red, filtrada
        cf = pasivo("C", "100nF")
        cf[1, 2] += filtro_mas, filtro_menos
    filtro_mas += pin(ina, "Vin+")
    filtro_menos += pin(ina, "Vin-")
    vbus += pin(ina, "Vbus")

    for k, ref in ((1, "J9"), (2, "J10")):  # sensores de luz OPT3001 en placas satélite
        j = pieza("JST4")
        j.ref = ref
        j[1, 2, 3, 4] += r["gnd"], r["v33"], s["SDA"], s["SCL"]


@subcircuit
def buses(r, s):
    rs485 = pieza("SP3485")
    rs485.ref = "U8"
    rs485["VCC"] += r["v33"]
    rs485["GND"] += r["gnd"]
    s["RS485_RX"] += pin(rs485, "RO")
    rs485["DI"] += s["RS485_TX"]
    rs485["DE"] += s["RS485_DE"]
    s["RS485_DE"] += pin(rs485, "~{RE}")
    with junto_a("U8"):
        desacople(r["v33"], r["gnd"], "100nF")
    a, b = Net("RS485_A"), Net("RS485_B")
    rs485["A"] += a
    rs485["B"] += b
    j = pieza("BORNERA3")
    j.ref = "J20"
    j[1, 2, 3] += a, b, r["gnd"]

    can = pieza("SN65HVD230")
    can.ref = "U9"
    can["VCC"] += r["v33"]
    can["GND"] += r["gnd"]
    can["D"] += s["CAN_TX"]
    can["R"] += s["CAN_RX"]
    can["Rs"] += r["gnd"]  # alta velocidad
    sin_conexion(can, "Vref")
    with junto_a("U9"):
        desacople(r["v33"], r["gnd"], "100nF")
    h, l = Net("CAN_H"), Net("CAN_L")
    can["CANH"] += h
    can["CANL"] += l
    j = pieza("BORNERA3")
    j.ref = "J21"
    j[1, 2, 3] += h, l, r["gnd"]

    for (x, y), ref in (((a, b), "JP1"), ((h, l), "JP2")):  # terminación de 120 Ω con puente
        medio = Net(f"TERM_{ref}")
        with junto_a(ref):
            rt = pasivo("R", "120", "Resistor_SMD:R_1206_3216Metric")
            rt[1, 2] += x, medio
        jp = pieza("PIN1x2")
        jp.ref = ref
        jp[1, 2] += medio, y


@subcircuit
def antirrobo_y_salidas(r, s):
    j = pieza("BORNERA3")
    j.ref = "J22"  # contactos de puerta: cierran a GND
    j[1, 2, 3] += Net("PUERTA_GAB_EXT"), Net("PUERTA_CAJ_EXT"), r["gnd"]
    for externo, interno in ((j[1], s["PUERTA_GABINETE"]), (j[2], s["PUERTA_CAJON"])):
        with junto_a("J22"):
            rs = pasivo("R", "1k")
            rs[1, 2] += externo, interno
            pull(interno, r["v33"])
            c = pasivo("C", "100nF")
            c[1, 2] += interno, r["gnd"]

    salidas = pieza("BORNERA4")
    salidas.ref = "J23"  # 1: +24 V, 2: sirena (-), 3: baliza/aux (-), 4: GND
    salidas[1] += r["v24_sal"]
    salidas[4] += r["gnd"]
    for k, control in ((2, s["ALARMA"]), (3, s["AUX"])):
        q = pieza("NMOS60V")
        d = pieza("SS34")
        carga = Net(f"CARGA_{k}")
        salidas[k] += carga
        q["D"] += carga
        q["S"] += r["gnd"]
        with junto_a("J23"):
            rg, rpd = pasivo("R", "100"), pasivo("R", "100k")
            rg[1, 2] += control, q["G"]
            rpd[1, 2] += q["G"], r["gnd"]
        d["A"] += carga
        d["K"] += r["v24_sal"]  # diodo de rueda libre para sirenas y relés

    exp = pieza("PIN2x5")
    exp.ref = "J24"  # puerto de expansión: radar, cámara u otros
    señales = [r["v33"], r["gnd"], s["SDA"], s["SCL"], s["EXP_GPIO1"], s["EXP_GPIO2"], s["EXP_GPIO3"], r["gnd"],
               r["v24_sal"], r["gnd"]]
    for n, red in enumerate(señales, 1):
        exp[n] += red


def circuito() -> dict:
    r = {"gnd": Net("GND"), "v24": Net("+24V"), "v24_sal": Net("+24V_SAL"), "v38": Net("+3V8"),
         "v33": Net("+3V3")}
    s = {nombre: Net(nombre) for nombre in p.GPIO}
    s.update({señal: Net(señal) for señal in p.EXPANSOR.values()})
    entrada(r)
    buck("3V8", "U14", r["v24"], r["gnd"], r["v38"], "35.7k", "10uH",
         ["330uF/6.3V", "22uF/10V", "22uF/10V", "22uF/10V"])
    buck("3V3", "U15", r["v24"], r["gnd"], r["v33"], "43.2k", "10uH", ["22uF/10V", "22uF/10V"])
    mcu(r, s)
    cadenas(r, s)
    modem(r, s)
    gnss(r, s)
    sensores(r, s)
    buses(r, s)
    antirrobo_y_salidas(r, s)
    bandera(r["gnd"], r["v24"], r["v38"], r["v33"], Net.fetch("+BAT_F"), Net.fetch("VBUS_USB"))
    for i in range(4):
        h = pieza("AGUJERO_M3")
        h.ref = f"H{i + 1}"
    return r
