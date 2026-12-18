"""Tarjeta del módulo LED de 320 x 160 mm (16 x 8 px), dibujada para 4 LED por píxel.

Dos grupos idénticos, A y B: cada uno con su buck de 24 → 6 V, su LDO de 3.3 V y 8
TLC5926 (uno por fila). La variante de 2 LED monta solo el grupo A y cierra la cadena
de datos con el puente R301; la de 4 LED monta todo y usa R302.

Cadena de datos: entra por la IDC inferior, recorre A fila 7 → A fila 0, luego
B fila 7 → B fila 0, y sale por la IDC superior hacia el módulo de arriba.
"""
from skidl import Net, subcircuit

import params as p
from circuitos.base import bandera, pasivo, pieza

GRUPOS = ("A", "B")


def montado(grupo: str, variante: str) -> bool:
    return grupo == "A" or p.VARIANTES[variante]["cadenas_por_pixel"] == 2


def ref_led(grupo: str, fila: int, col: int, k: int) -> str:
    return f"D{GRUPOS.index(grupo) + 1}{fila}{col:02d}{k}"


def ref_driver(grupo: str, fila: int) -> str:
    return f"U{GRUPOS.index(grupo) + 1}0{fila + 1}"


@subcircuit
def buck_6v(grupo, v24, gnd, v6, pg, dnp):
    n = GRUPOS.index(grupo) + 1
    u = pieza("LMR33630", dnp=dnp)
    u.ref = f"U{n}"
    sw, boot, fb, vcc = Net(f"SW_{grupo}"), Net(f"BOOT_{grupo}"), Net(f"FB_{grupo}"), Net(f"VCC_{grupo}")
    u[2] += v24
    u[3] += v24  # EN a VIN: arranca con el bus; el BMS ya corta por baja tensión
    u[1, 9] += gnd
    u[4] += pg
    u[5] += fb
    u[6] += vcc
    u[7] += boot
    u[8] += sw
    for valor, huella in (("10uF/50V", "Capacitor_SMD:C_1210_3225Metric"),) * 2 + (("100nF/50V", None),):
        c = pasivo("C", valor, huella, dnp, grupo=u.ref)
        c[1] += v24
        c[2] += gnd
    cvcc = pasivo("C", "1uF", dnp=dnp, grupo=u.ref)
    cvcc[1, 2] += vcc, gnd
    cboot = pasivo("C", "100nF", dnp=dnp, grupo=u.ref)
    cboot[1, 2] += boot, sw
    bobina = pasivo("L", "15uH", dnp=dnp, nota="Isat 4 A ≥ 3.14 A del cálculo", grupo=u.ref)
    bobina[1, 2] += sw, v6
    rtop, rbot = pasivo("R", "100k", dnp=dnp, grupo=u.ref), pasivo("R", "20k", dnp=dnp, grupo=u.ref)
    rtop[1, 2] += v6, fb
    rbot[1, 2] += fb, gnd
    for _ in range(3):
        c = pasivo("C", "22uF/16V", "Capacitor_SMD:C_1206_3216Metric", dnp, grupo=u.ref)
        c[1, 2] += v6, gnd


@subcircuit
def ldo_33(grupo, v6, gnd, v33, dnp):
    u = pieza("AMS1117", dnp=dnp)
    u.ref = f"U{GRUPOS.index(grupo) + 3}"
    u[3] += v6
    u[2] += v33
    u[1] += gnd
    cin = pasivo("C", "10uF/16V", "Capacitor_SMD:C_0805_2012Metric", dnp, grupo=u.ref)
    cin[1, 2] += v6, gnd
    cout = pasivo("C", "22uF/10V", "Capacitor_SMD:C_0805_2012Metric", dnp, grupo=u.ref)
    cout[1, 2] += v33, gnd


@subcircuit
def fila(grupo, numero, v6, v33, gnd, sdi, sdo, clk, lat, oe, dnp, variante):
    u = pieza("TLC592x", dnp=dnp)
    u.ref = ref_driver(grupo, numero)
    u["VDD"] += v33
    u["GND"] += gnd
    u["SDI"] += sdi
    u["SDO"] += sdo
    u["CLK"] += clk
    u["LE"] += lat
    u["~{OE}"] += oe
    rext = Net(f"REXT_{grupo}{numero}")
    u["R-EXT"] += rext
    r = pasivo("R", str(p.VARIANTES[variante]["rext_ohm"]), dnp=dnp, nota="1 %; 931 Ω con 2 LED, 1 kΩ con 4 LED", grupo=u.ref)
    r.ref = f"R{GRUPOS.index(grupo) + 1}{numero}0"
    r[1, 2] += rext, gnd
    c = pasivo("C", "100nF", dnp=dnp, grupo=u.ref)
    c[1, 2] += v33, gnd
    for col in range(p.TLC_CANALES):
        medio = Net(f"M_{grupo}{numero}_{col}")
        salida = Net(f"OUT_{grupo}{numero}_{col}")
        d1, d2 = pieza("LED", dnp=dnp), pieza("LED", dnp=dnp)
        d1.ref, d2.ref = ref_led(grupo, numero, col, 1), ref_led(grupo, numero, col, 2)
        d1["A"] += v6
        d1["K"] += medio
        d2["A"] += medio
        d2["K"] += salida
        u[f"OUT{col}"] += salida


@subcircuit
def interfaz(v33, gnd, ent, sal, sdi_primera, sdo_ultima, clk_l, lat_l, oe_l):
    """Buffer 74LVC245: reconstruye CLK/LAT/OE para los drivers y para el módulo siguiente."""
    u = pieza("LVC245")
    u.ref = "U5"
    u[20] += v33
    u[10] += gnd
    u[1] += v33  # DIR: A → B
    u[19] += gnd  # ~OE habilitado
    c = pasivo("C", "100nF", grupo="U5")
    c[1, 2] += v33, gnd
    canales = [  # (entrada A, salida B, destino)
        (ent["CLK"], clk_l), (ent["LAT"], lat_l), (ent["OE"], oe_l),
        (ent["CLK"], sal["CLK"]), (ent["LAT"], sal["LAT"]), (ent["OE"], sal["OE"]),
        (ent["DAT"], sdi_primera), (sdo_ultima, sal["DAT"]),
    ]
    for i, (a, destino) in enumerate(canales):
        u[2 + i] += a
        b = Net(f"B{i + 1}_BUF")
        u[18 - i] += b
        r = pasivo("R", "33", nota="amortigua reflexiones en pistas y cable plano", grupo="U5")
        r[1, 2] += b, destino
    # Sin cable conectado: OE alto (pantalla apagada) y el resto en bajo
    for nombre, destino in (("CLK", gnd), ("LAT", gnd), ("DAT", gnd), ("OE", v33)):
        r = pasivo("R", "10k", grupo="U5")
        r[1, 2] += ent[nombre], destino


def circuito(variante: str) -> dict:
    v24, gnd = Net("+24V"), Net("GND")
    v24f = Net("+24V_F")
    falla = Net("FALLA")
    ent = {s: Net(f"{s}_IN") for s in ("CLK", "DAT", "LAT", "OE")}
    sal = {s: Net(f"{s}_OUT") for s in ("CLK", "DAT", "LAT", "OE")}

    for i in (1, 2):  # borneras en paralelo: entrada del bus y salida al módulo de arriba
        j = pieza("BORNERA2")
        j.ref = f"J{i}"
        j[1, 2] += v24, gnd
    f = pasivo("F", "3A", nota="fusible rápido 63 V", grupo="J1")
    f.ref = "F1"
    f[1, 2] += v24, v24f
    tvs = pieza("SMAJ30A")
    tvs.ref = "D1"
    tvs.fields["Grupo PCB"] = "J1"
    tvs[1, 2] += v24f, gnd  # pad 1 de D_SMA = cátodo
    bulk = pasivo("CP", "47uF/35V", "Capacitor_SMD:CP_Elec_6.3x7.7", grupo="J1")
    bulk[1, 2] += v24f, gnd

    for nombre, (s, j) in (("entrada", (ent, "J3")), ("salida", (sal, "J4"))):
        idc = pieza("IDC2x5")
        idc.ref = j
        for pin, señal in p.IDC_PINES.items():
            idc[pin] += gnd if señal == "GND" else falla if señal == "FALLA" else s[señal]

    clk_l, lat_l, oe_l = Net("CLK_L"), Net("LAT_L"), Net("OE_L")
    rieles = {}
    for g in GRUPOS:
        dnp = not montado(g, variante)
        v6, v33 = Net(f"+6V_{g}"), Net(f"+3V3_{g}")
        buck_6v(g, v24f, gnd, v6, falla, dnp)
        ldo_33(g, v6, gnd, v33, dnp)
        rieles[g] = (v6, v33, dnp)

    sdi_primera = Net("SDI_A7")
    sdo = sdi_primera
    finales = {}
    for g in GRUPOS:
        v6, v33, dnp = rieles[g]
        for numero in reversed(range(p.MODULO_PX[1])):
            siguiente = Net(f"SDO_{g}{numero}")
            fila(g, numero, v6, v33, gnd, sdo, siguiente, clk_l, lat_l, oe_l, dnp, variante)
            sdo = siguiente
        finales[g] = sdo
    sdo_ultima = Net("SDO_FIN")
    for g, ref in (("A", "R301"), ("B", "R302")):
        usa = (g == "A") == (p.VARIANTES[variante]["cadenas_por_pixel"] == 1)
        r = pasivo("R", "0", dnp=not usa, nota="cierra la cadena de datos según la variante", grupo="U5")
        r.ref = ref
        r[1, 2] += finales[g], sdo_ultima

    interfaz(rieles["A"][1], gnd, ent, sal, sdi_primera, sdo_ultima, clk_l, lat_l, oe_l)
    bandera(gnd, v24, v24f, *(rieles[g][0] for g in GRUPOS))
    for i in range(4):
        h = pieza("AGUJERO_M4")
        h.ref = f"H{i + 1}"
    return {"gnd": gnd, "v24": v24}
