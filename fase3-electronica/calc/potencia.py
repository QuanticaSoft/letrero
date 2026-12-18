"""Rieles de alimentación: diseño de los buck LMR33630, bus de 24 V por columna y consumo del controlador."""
import math

import params as p
from calc import Verificacion, mayor_o_igual, menor_o_igual
from calc.led import calcular as calcular_led


def e96(valor_ohm: float) -> float:
    """Valor E96 más cercano."""
    decada = 10 ** (math.floor(math.log10(valor_ohm)) - 1)
    return min((v * decada for v in p.E96 + (100.0,)), key=lambda x: abs(x - valor_ohm))


def buck(v_salida: float, i_carga: float) -> dict:
    b = p.BUCK
    rfbb = e96(p.RFB_SUPERIOR * b["vfb"] / (v_salida - b["vfb"]))
    v_real = b["vfb"] * (1 + p.RFB_SUPERIOR / rfbb)
    vin_max = p.V_BUS_DISENO[1]
    delta_i = b["rizado_rel"] * b["i_max_a"]
    l_min_uh = (vin_max - v_real) * v_real / (vin_max * b["fsw_hz"] * delta_i) * 1e6
    l_uh = min(x for x in p.INDUCTORES_UH if x >= l_min_uh)
    rizado = (vin_max - v_real) * v_real / (vin_max * b["fsw_hz"] * l_uh * 1e-6)
    return {
        "v_objetivo": v_salida, "rfbb_ohm": rfbb, "v_real": v_real, "l_uh": l_uh,
        "isat_min_a": i_carga + rizado / 2, "i_carga_a": i_carga,
        "t_on_min_s": v_real / vin_max / b["fsw_hz"],
    }


def ancho_pista_mm(corriente_a: float) -> float:
    """IPC-2221, capa externa: I = 0.048 dT^0.44 A^0.725, A en mil²."""
    area_mil2 = (corriente_a / (0.048 * p.DT_PISTA_C ** 0.44)) ** (1 / 0.725)
    espesor_mil = 1.37 * p.ESPESOR_COBRE_OZ
    return area_mil2 / espesor_mil * 0.0254


def ancho_microstrip_mm(z_ohm: float) -> float:
    """IPC-2141: Z0 = 87 / sqrt(εr + 1.41) · ln(5.98 h / (0.8 w + t)), despejado para w."""
    k = math.exp(z_ohm * math.sqrt(p.ER_PREPREG + 1.41) / 87)
    return (5.98 * p.PREPREG_MM / k - p.COBRE_EXTERNO_MM) / 0.8


def z_microstrip_ohm(ancho_mm: float) -> float:
    return 87 / math.sqrt(p.ER_PREPREG + 1.41) * math.log(5.98 * p.PREPREG_MM / (0.8 * ancho_mm + p.COBRE_EXTERNO_MM))


def calcular() -> dict:
    led = calcular_led()["variantes"]
    v_min = p.V_BUS_DISENO[0] + 2  # la batería no baja de 20 V: lo corta el BMS
    columnas = {}
    for nombre, v in led.items():
        i_modulo = v["p_modulo_w"] / v_min
        i_columna = p.MODULOS_POR_CADENA * i_modulo
        awg = next(a for a in sorted(p.AWG, reverse=True)
                   if p.AWG[a]["i_max_a"] >= i_columna
                   and 2 * p.L_CABLE_COLUMNA_M * p.AWG[a]["ohm_km"] / 1000 * i_columna / v_min <= p.CAIDA_MAX_BUS)
        caida = 2 * p.L_CABLE_COLUMNA_M * p.AWG[awg]["ohm_km"] / 1000 * i_columna
        columnas[nombre] = {
            "i_modulo_a": i_modulo, "i_columna_a": i_columna, "awg": awg, "caida_v": caida,
            "fusible_a": min(f for f in p.FUSIBLES_A if f >= 1.25 * i_columna),
            "ancho_pista_mm": ancho_pista_mm(i_columna),
            "i_total_a": p.CADENAS * i_columna,
        }
    medio = sum(m for m, _ in p.CONSUMOS_CONTROL.values())
    pico = sum(x for _, x in p.CONSUMOS_CONTROL.values())
    i_modem_pico = p.MODEM_I_PICO_A
    i_control_pico = pico / p.EFICIENCIA_BUCK_CONTROL / v_min
    return {
        "buck_led": buck(p.V_LED, max(v["i_buck_a"] for v in led.values())),
        "buck_modem": buck(p.V_MODEM, i_modem_pico),
        "buck_33": buck(p.V_CONTROL, 0.8),
        "columnas": columnas,
        "control_medio_w": medio / p.EFICIENCIA_BUCK_CONTROL,
        "control_pico_w": pico / p.EFICIENCIA_BUCK_CONTROL,
        "control_wh_dia": 24 * medio / p.EFICIENCIA_BUCK_CONTROL,
        "i_control_pico_a": i_control_pico,
        "v_shunt_max_v": p.SHUNT["r_ohm"] * p.SHUNT["i_max_a"],
        "i_max_bateria_a": max(c["i_total_a"] for c in columnas.values()) + i_control_pico,
        "ancho_rf_mm": p.PCB_ANCHOS_CONTROLADOR["RF_LTE"],
        "z_rf_ohm": z_microstrip_ohm(p.PCB_ANCHOS_CONTROLADOR["RF_LTE"]),
        "ancho_3v8_necesario_mm": ancho_pista_mm(p.MODEM_I_PICO_A),
    }


def verificar(r: dict) -> list[Verificacion]:
    checks = []
    for clave, nombre in (("buck_led", "6 V de los LED"), ("buck_modem", "3.8 V del módem"),
                          ("buck_33", "3.3 V de la lógica")):
        b = r[clave]
        checks += [
            menor_o_igual(f"Buck {nombre}: error de la tensión con el divisor E96", abs(b["v_real"] / b["v_objetivo"] - 1),
                          0.01, "-", f"RFBT 100 kΩ, RFBB {b['rfbb_ohm'] / 1000:.3g} kΩ → {b['v_real']:.3f} V"),
            mayor_o_igual(f"Buck {nombre}: tiempo de encendido mínimo a {p.V_BUS_DISENO[1]:g} V",
                          b["t_on_min_s"] * 1e9, p.BUCK["t_on_min_s"] * 1e9, "ns", f"L = {b['l_uh']:g} µH"),
            menor_o_igual(f"Buck {nombre}: corriente de carga", b["i_carga_a"], p.BUCK["i_max_a"], "A",
                          f"inductor con Isat ≥ {b['isat_min_a']:.1f} A"),
        ]
    for nombre, c in r["columnas"].items():
        checks += [
            menor_o_igual(f"[{nombre}] Caída en el cable de columna AWG {c['awg']}", c["caida_v"] / (p.V_BUS_DISENO[0] + 2),
                          p.CAIDA_MAX_BUS, "-", f"{c['i_columna_a']:.1f} A, {p.L_CABLE_COLUMNA_M:g} m ida y vuelta"),
            menor_o_igual(f"[{nombre}] Corriente por la bornera del módulo inferior", c["i_columna_a"],
                          p.BORNERA_I_MAX_A, "A", "el bus de 24 V pasa de un módulo al de arriba"),
            menor_o_igual(f"[{nombre}] Ancho de pista del puente de 24 V (IPC-2221, {p.ESPESOR_COBRE_OZ} oz)",
                          c["ancho_pista_mm"], p.ANCHO_PISTA_BUS_MAX_MM, "mm", f"ΔT {p.DT_PISTA_C} °C"),
            mayor_o_igual(f"[{nombre}] Fusible del módulo frente a su corriente", p.I_FUSIBLE_MODULO_A,
                          1.25 * c["i_modulo_a"], "A", f"{c['i_modulo_a']:.2f} A a 20 V"),
        ]
    checks += [
        mayor_o_igual("Capacidad junto al VBAT del módem", p.C_MODEM_UF, p.MODEM_C_MIN_UF, "µF",
                      f"picos de {p.MODEM_I_PICO_A} A (A7670 Hardware Design, cap. 3.1)"),
        Verificacion("Tensión del riel del módem dentro de VBAT", r["buck_modem"]["v_real"], p.MODEM_VBAT[2], "V",
                     p.MODEM_VBAT[0] <= r["buck_modem"]["v_real"] <= p.MODEM_VBAT[2], "3.4-4.2 V"),
        menor_o_igual("Corriente de pico del controlador frente a su fusible", r["i_control_pico_a"],
                      p.CORRIENTE_CONTROL_MAX_A, "A", f"{r['control_pico_w']:.1f} W con el módem transmitiendo"),
        menor_o_igual("Tensión máxima en el shunt del INA226", r["v_shunt_max_v"], p.INA226_VSHUNT_MAX_V, "V",
                      f"{p.SHUNT['i_max_a']} A en {p.SHUNT['r_ohm'] * 1000:g} mΩ"),
        mayor_o_igual("Rango del shunt frente a la corriente máxima de la batería", p.SHUNT["i_max_a"],
                      r["i_max_bateria_a"], "A", "pantalla de 4 LED toda encendida + controlador"),
        menor_o_igual("Tensión máxima del bus frente al VIN máx. del LMR33630", p.V_BUS_DISENO[1], p.BUCK["vin_max"], "V"),
        Verificacion("Impedancia de las pistas de antena (microstrip sobre GND, IPC-2141)", r["z_rf_ohm"], p.Z_RF_OHM,
                     "Ω", abs(r["z_rf_ohm"] / p.Z_RF_OHM - 1) <= 0.1,
                     f"{r['ancho_rf_mm']} mm sobre {p.PREPREG_MM} mm de prepreg; ±10 %"),
        menor_o_igual("Ancho de pista del riel de 3.8 V del módem (IPC-2221)", r["ancho_3v8_necesario_mm"],
                      p.PCB_ANCHOS_CONTROLADOR["+3V8"], "mm", f"{p.MODEM_I_PICO_A} A de pico, ΔT {p.DT_PISTA_C} °C"),
    ]
    return checks
