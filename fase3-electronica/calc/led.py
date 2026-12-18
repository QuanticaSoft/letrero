"""Brillo real con el LED elegido, corriente de los TLC5926 (TLC592x, SLVS677C) y temperatura de los drivers.

La intensidad del LED se escala linealmente con la corriente (fig. 2 de la hoja de Cree,
casi recta hasta 50 mA). La luminancia es la intensidad de un píxel por la transmisión
de la ventana, dividida por el área del píxel.
"""
import params as p
from calc import Verificacion, mayor_o_igual, menor_o_igual
from calc.fase2 import fraccion_encendida


def corriente_tlc_ma(rext_ohm: float) -> float:
    return 1000 * p.TLC_VREF * p.TLC_VG_DEFECTO / rext_ohm * p.TLC_RELACION_CM1


def rext_para(corriente_ma: float) -> float:
    return 1000 * p.TLC_VREF * p.TLC_VG_DEFECTO * p.TLC_RELACION_CM1 / corriente_ma


def luminancia(cadenas: int, corriente_ma: float, iv_20ma_cd: float) -> float:
    iv = iv_20ma_cd * corriente_ma / p.LED_I_PRUEBA_MA
    area_m2 = (p.PASO / 1000) ** 2
    return cadenas * p.LEDS_POR_CADENA * iv * p.fase2.TRANSMISION_POLICARBONATO / area_m2


def corriente_max_led_ma(t_ambiente: float) -> float:
    (t0, i0), (t1, i1) = p.LED_DERATEO
    if t_ambiente <= t0:
        return i0
    return i0 + (i1 - i0) * (t_ambiente - t0) / (t1 - t0)


def vf(vf_25: float, t: float) -> float:
    return vf_25 + p.LED_COEF_VF * (t - 25)


def calcular() -> dict:
    fraccion = fraccion_encendida()
    px_modulo = p.MODULO_PX[0] * p.MODULO_PX[1]
    modulos = p.fase2.MODULOS[0] * p.fase2.MODULOS[1]
    t_led_caliente = p.T_GABINETE_MAX + 15  # unión del LED sobre el aire del gabinete
    variantes = {}
    for nombre, v in p.VARIANTES.items():
        i_ma = corriente_tlc_ma(v["rext_ohm"])
        cadenas_modulo = px_modulo * v["cadenas_por_pixel"]
        # Driver más cargado: 16 canales encendidos, Vf típico en caliente
        vo = p.V_LED - p.LEDS_POR_CADENA * vf(p.LED_VF_TIP, t_led_caliente)
        p_driver = p.TLC_CANALES * vo * i_ma / 1000 + p.V_LOGICA * p.TLC_IDD_MA / 1000
        i_logica_grupo = (p.TLC_IDD_MA * v["drivers"] / v["bucks"] + p.I_BUFFER_MA) / 1000
        p_ldo = (p.V_LED - p.V_LOGICA) * i_logica_grupo
        i_buck = cadenas_modulo / v["bucks"] * i_ma / 1000 + i_logica_grupo
        p_salida_led = cadenas_modulo * p.V_LED * i_ma / 1000
        p_modulo = (p_salida_led + v["bucks"] * p.V_LED * i_logica_grupo) / p.BUCK["eficiencia"]
        p_pico = modulos * p_modulo
        energia = sum(h * b * fraccion["media"] * p_pico for _, h, b in p.fase2.PERFIL_BRILLO)
        variantes[nombre] = {
            **v,
            "corriente_ma": i_ma,
            "leds_modulo": cadenas_modulo * p.LEDS_POR_CADENA,
            "luminancia_min": luminancia(v["cadenas_por_pixel"], i_ma, p.LED_IV_MIN_CD),
            "luminancia_tip": luminancia(v["cadenas_por_pixel"], i_ma, p.LED_IV_TIP_CD),
            "vo_driver_v": vo,
            "p_driver_w": p_driver,
            "tj_driver_c": p.T_GABINETE_MAX + p_driver * p.TLC_RTHJA_PCB,
            "tj_driver_1capa_c": p.T_GABINETE_MAX + p_driver * p.TLC_RTHJA_1CAPA,
            "p_ldo_w": p_ldo,
            "tj_ldo_c": p.T_GABINETE_MAX + p_ldo * p.LDO_MODULO["rthja"],
            "i_buck_a": i_buck,
            "p_modulo_w": p_modulo,
            "p_pico_w": p_pico,
            "p_mensaje_max_w": p_pico * fraccion["maxima"],
            "energia_led_wh_dia": energia,
        }
    return {
        "variantes": variantes,
        "fraccion": fraccion,
        "iv_pixel_necesaria_cd": p.fase2.LUMINANCIA_OBJETIVO_CD_M2 * (p.PASO / 1000) ** 2
                                 / p.fase2.TRANSMISION_POLICARBONATO,
        "i_max_led_caliente_ma": corriente_max_led_ma(p.T_GABINETE_MAX),
        "v_cadena_frio_v": p.LEDS_POR_CADENA * vf(p.LED_VF_MAX, p.T_AMBIENTE_MIN) + p.TLC_VO_MIN_V,
        "rext_20ma_ohm": rext_para(20),
    }


def verificar(r: dict) -> list[Verificacion]:
    objetivo = p.fase2.LUMINANCIA_OBJETIVO_CD_M2
    v4 = r["variantes"]["4 LED"]
    checks = [
        mayor_o_igual("Luminancia garantizada con 4 LED por píxel (bin mínimo, 25 °C)", v4["luminancia_min"],
                      objetivo, "cd/m²", f"{v4['corriente_ma']:.1f} mA por cadena; objetivo de la Fase 2"),
        menor_o_igual("Tensión de la cadena con Vf máx. en el frío del altiplano", r["v_cadena_frio_v"],
                      p.V_LED, "V", f"{p.T_AMBIENTE_MIN} °C; 2 LED + VO mín. del TLC5926"),
    ]
    for nombre, v in r["variantes"].items():
        lo, hi = p.LED_I_RECOMENDADA_MA
        checks += [
            Verificacion(f"[{nombre}] Corriente dentro del rango recomendado por Cree", v["corriente_ma"], hi, "mA",
                         lo <= v["corriente_ma"] <= hi, f"Rext = {v['rext_ohm']} Ω; rango {lo}-{hi} mA"),
            menor_o_igual(f"[{nombre}] Corriente frente al derateo del LED a {p.T_GABINETE_MAX} °C", v["corriente_ma"],
                          r["i_max_led_caliente_ma"], "mA", "fig. 4 de la hoja de Cree"),
            mayor_o_igual(f"[{nombre}] Tensión sobre el driver (VO mín. 0.6 V)", v["vo_driver_v"],
                          p.TLC_VO_MIN_V, "V", "Vf típico en caliente"),
            menor_o_igual(f"[{nombre}] Tj del TLC5926 con 16 canales encendidos", v["tj_driver_c"], p.TJ_DISENO_MAX,
                          "°C", f"{v['p_driver_w']:.2f} W; {p.TLC_RTHJA_PCB:g} °C/W estimado; "
                                f"con la cifra de 1 capa: {v['tj_driver_1capa_c']:.0f} °C (corta a 150 °C)"),
            menor_o_igual(f"[{nombre}] Tj del LDO de 3.3 V de cada grupo", v["tj_ldo_c"], p.TJ_DISENO_MAX, "°C",
                          f"{v['p_ldo_w']:.2f} W en SOT-223"),
            menor_o_igual(f"[{nombre}] Corriente de cada buck de 6 V", v["i_buck_a"], p.BUCK["i_max_a"] * 0.95, "A",
                          f"{p.BUCK['mpn']} de {p.BUCK['i_max_a']:g} A, con 5 % de margen"),
        ]
    return checks
