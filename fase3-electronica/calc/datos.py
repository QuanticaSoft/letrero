"""Cadena de datos de cada columna, atenuación por OE y asignación de pines del ESP32-S3."""
from collections import Counter

import params as p
from calc import Verificacion, mayor_o_igual, menor_o_igual

GPIO_WROOM1 = set(range(0, 22)) | set(range(35, 49))  # pines expuestos por el ESP32-S3-WROOM-1
RELOJ_LEDC_HZ = 80e6


def calcular() -> dict:
    cadena = {}
    for nombre, v in p.VARIANTES.items():
        bits = p.MODULOS_POR_CADENA * v["drivers"] * p.TLC_CANALES
        cadena[nombre] = {"bits": bits, "t_cuadro_ms": 1000 * bits / p.F_RELOJ_HZ,
                          "cuadros_max_hz": p.F_RELOJ_HZ / bits}
    usados = list(p.GPIO.values())
    noche = min(b for _, _, b in p.fase2.PERFIL_BRILLO)
    return {
        "cadena": cadena,
        "gpio_repetidos": [g for g, n in Counter(usados).items() if n > 1],
        "gpio_invalidos": sorted(set(usados) - GPIO_WROOM1),
        "gpio_psram": sorted(set(usados) & p.GPIO_PROHIBIDOS),
        "gpio_strapping": sorted(set(usados) & p.GPIO_STRAPPING),
        "gpio_libres": sorted(GPIO_WROOM1 - set(usados) - p.GPIO_PROHIBIDOS),
        "i2c_repetidas": [hex(d) for d, n in Counter(p.I2C_DIRECCIONES.values()).items() if n > 1],
        "pwm_reloj_hz": p.PWM_OE_HZ * 2 ** p.PWM_BITS,
        "pasos_noche": noche * 2 ** p.PWM_BITS,
    }


def verificar(r: dict) -> list[Verificacion]:
    checks = [
        mayor_o_igual(f"[{n}] Cuadros por segundo que admite la cadena a {p.F_RELOJ_HZ / 1e6:g} MHz", c["cuadros_max_hz"],
                      p.REFRESCO_MIN_HZ, "Hz", f"{c['bits']} bits por columna, {c['t_cuadro_ms']:.2f} ms")
        for n, c in r["cadena"].items()
    ]
    checks += [
        menor_o_igual("GPIO asignados dos veces", len(r["gpio_repetidos"]), 0, "-", str(r["gpio_repetidos"] or "")),
        menor_o_igual("GPIO que el WROOM-1 no expone", len(r["gpio_invalidos"]), 0, "-", str(r["gpio_invalidos"] or "")),
        menor_o_igual("GPIO usados por la PSRAM octal", len(r["gpio_psram"]), 0, "-"),
        Verificacion("Pines de strapping usados solo para BOOT y el LED (estados seguros al arrancar)",
                     len(r["gpio_strapping"]), 2, "-", set(r["gpio_strapping"]) <= {0, 46}, str(r["gpio_strapping"])),
        menor_o_igual("Direcciones I2C repetidas", len(r["i2c_repetidas"]), 0, "-", str(r["i2c_repetidas"] or "")),
        menor_o_igual("Reloj del PWM de OE frente al temporizador LEDC", r["pwm_reloj_hz"], RELOJ_LEDC_HZ, "Hz",
                      f"{p.PWM_OE_HZ} Hz x {p.PWM_BITS} bits"),
        mayor_o_igual("Pasos de PWM en el brillo nocturno", r["pasos_noche"], 100, "-",
                      "atenuación suave sin escalones visibles"),
    ]
    return checks
