"""Genera todo lo de la Fase 3: cálculos, memoria, esquemáticos KiCad, BOM, las 3 PCB y láminas.

Uso:  ../.venv/bin/python build.py [--sin-kicad] [--rutear]
KiCad 10 debe estar instalado (o KICAD_APP debe apuntar a KiCad.app); con --sin-kicad solo se hacen
los cálculos, la memoria y las láminas. --rutear corre Freerouting en las PCB (15-60 min por placa);
sin él se reimporta el último ruteo guardado si la colocación no cambió (ver pcb/ruteo.py).
"""
import sys
from datetime import date
from pathlib import Path

from matplotlib.backends.backend_pdf import PdfPages

import params as p
from calc.resumen import ejecutar
from planos import e01_bloques, e02_cableado

AQUI = Path(__file__).parent
SALIDA = AQUI / "salida"
MEMORIA = AQUI.parent / "docs" / "fase3" / "memoria-calculo.md"
TARJETAS = (("modulo", list(p.VARIANTES)), ("controlador", ["unica"]), ("sensor_luz", ["unica"]))


def _fmt(v) -> str:
    return f"{v:.4g}" if isinstance(v, float) else str(v)


PCBS = (("módulo", "pcb"), ("controlador", "pcb_controlador"), ("sensor de luz", "pcb_sensor"))


def generar_kicad(rutear: bool = False) -> dict:
    from circuitos.generar import erc, generar
    from pcb import controlador_pcb, modulo_pcb, sensor_pcb

    salida = {}
    for placa, variantes in TARJETAS:
        r = generar(placa, variantes)
        if "esquematico" in r:
            r["erc"] = erc(Path(r["esquematico"]))
        salida[placa] = r
        print(f"KiCad {placa}: {r['piezas']} piezas, {r['redes']} redes, ERC {r.get('erc')}, "
              f"diferencias esquemático-netlist {len(r.get('diferencias_esquematico', []))}")
    salida["pcb"] = modulo_pcb.generar(rutear)
    salida["pcb_controlador"] = controlador_pcb.generar(rutear)
    salida["pcb_sensor"] = sensor_pcb.generar(rutear)
    for nombre, clave in PCBS:
        d = salida[clave]
        print(f"PCB {nombre}: {d['ruteo']}, DRC {d['drc']['violaciones']}, {d['drc']['sin_rutear']} conexiones "
              f"sin rutear, solapes {len(d['solapes'])}, fuera del borde {len(d['fuera'])}")
    return salida


def _fallas_kicad(k: dict) -> list[str]:
    fallas = []
    for placa, _ in TARJETAS:
        r = k[placa]
        if "esquematico_error" in r:
            fallas.append(f"{placa}: no se generó el esquemático ({r['esquematico_error']})")
        if r.get("erc"):
            fallas.append(f"{placa}: ERC {r['erc']}")
        if r.get("diferencias_esquematico"):
            fallas.append(f"{placa}: el esquemático no coincide con la netlist")
    for nombre, clave in PCBS:
        d = k[clave]
        if d["drc"]["violaciones"] or d["solapes"] or d["fuera"] or d["sin_colocar"]:
            fallas.append(f"PCB {nombre}: {d['drc']['violaciones']} {d['solapes']} {d['fuera']} {d['sin_colocar']}")
    return fallas


def escribir_memoria(resultados, kicad: dict | None) -> int:
    led = resultados["LED y drivers"][0]
    pot = resultados["Alimentación"][0]
    dat = resultados["Datos y pines"][0]
    v = led["variantes"]
    lineas = [
        "# Fase 3: memoria de cálculo de la electrónica",
        "",
        f"Generada por `fase3-electronica/build.py` el {date.today():%d/%m/%Y}. No editar a mano: "
        "los valores salen de `fase3-electronica/params.py` y de la Fase 2.",
        "",
        "## LED y drivers",
        "",
        f"- Intensidad necesaria por píxel: {led['iv_pixel_necesaria_cd']:.2f} cd (Fase 2). Fracción encendida "
        f"del catálogo de mensajes: media {led['fraccion']['media']:.0%}, máxima {led['fraccion']['maxima']:.0%}.",
        f"- Corriente máxima del LED a {p.T_GABINETE_MAX} °C según la curva de reducción: "
        f"{led['i_max_led_caliente_ma']:.1f} mA. Tensión de una cadena de 2 LED en frío (-20 °C, Vf máx.): "
        f"{led['v_cadena_frio_v']:.2f} V.",
        "",
        "| Dato | 2 LED (prototipo) | 4 LED (diseño) |",
        "|---|---|---|",
    ]
    filas = [
        ("Cadenas de 2 LED por píxel", "cadenas_por_pixel", "{}"),
        ("TLC5926 por módulo", "drivers", "{}"),
        ("Buck de 6 V por módulo", "bucks", "{}"),
        ("Rext (Ω)", "rext_ohm", "{}"),
        ("Corriente por cadena (mA)", "corriente_ma", "{:.1f}"),
        ("Luminancia garantizada (cd/m², Iv mín.)", "luminancia_min", "{:.0f}"),
        ("Luminancia típica (cd/m²)", "luminancia_tip", "{:.0f}"),
        ("Tensión sobre el driver (V)", "vo_driver_v", "{:.2f}"),
        ("Potencia por TLC5926 (W)", "p_driver_w", "{:.2f}"),
        (f"Tj del TLC5926 a {p.T_GABINETE_MAX} °C (°C)", "tj_driver_c", "{:.0f}"),
        ("Tj con la RθJA de 1 capa (°C)", "tj_driver_1capa_c", "{:.0f}"),
        ("Tj del LDO (°C)", "tj_ldo_c", "{:.0f}"),
        ("Corriente de cada buck (A)", "i_buck_a", "{:.2f}"),
        ("Potencia del módulo al 100 % (W)", "p_modulo_w", "{:.1f}"),
        ("Pantalla completa al 100 % (W)", "p_pico_w", "{:.0f}"),
        ("Mensaje más cargado, pleno sol (W)", "p_mensaje_max_w", "{:.0f}"),
        ("Energía de LED por día (Wh)", "energia_led_wh_dia", "{:.0f}"),
    ]
    for nombre, clave, f in filas:
        lineas.append(f"| {nombre} | {f.format(v['2 LED'][clave])} | {f.format(v['4 LED'][clave])} |")
    lineas += ["", "## Alimentación", "", "| Convertidor | V objetivo | Rfb inferior | V real | L (µH) | "
               "Isat mín. (A) | Carga (A) |", "|---|---|---|---|---|---|---|"]
    for nombre, clave in (("Buck LED del módulo", "buck_led"), ("Buck del módem", "buck_modem"),
                          ("Buck 3.3 V del controlador", "buck_33")):
        b = pot[clave]
        lineas.append(f"| {nombre} | {b['v_objetivo']:g} | {b['rfbb_ohm'] / 1000:g} k | {b['v_real']:.3f} | "
                      f"{b['l_uh']} | {b['isat_min_a']:.2f} | {b['i_carga_a']:.2f} |")
    lineas += ["", "| Columna | Módulo (A) | Columna (A) | Cable | Caída (V) | Fusible (A) | Pista (mm) | "
               "Batería (A) |", "|---|---|---|---|---|---|---|---|"]
    for nombre, c in pot["columnas"].items():
        lineas.append(f"| {nombre} | {c['i_modulo_a']:.2f} | {c['i_columna_a']:.1f} | AWG {c['awg']} | "
                      f"{c['caida_v']:.2f} | {c['fusible_a']} | {c['ancho_pista_mm']:.1f} | {c['i_total_a']:.0f} |")
    lineas += [
        "",
        f"- Controlador: {pot['control_medio_w']:.2f} W de media, {pot['control_pico_w']:.1f} W de pico "
        f"({pot['i_control_pico_a']:.2f} A a 20 V), {pot['control_wh_dia']:.0f} Wh/día.",
        f"- Shunt de {p.SHUNT['r_ohm'] * 1000:g} mΩ: {pot['v_shunt_max_v'] * 1000:.0f} mV a "
        f"{pot['i_max_bateria_a']:.0f} A.",
        "",
        "## Datos y pines",
        "",
    ]
    for nombre, c in dat["cadena"].items():
        lineas.append(f"- Cadena {nombre}: {c['bits']} bits, {c['t_cuadro_ms']:.3f} ms por cuadro a "
                      f"{p.F_RELOJ_HZ / 1e6:g} MHz (hasta {c['cuadros_max_hz']:.0f} cuadros/s).")
    lineas += [
        f"- PWM de OE: {p.PWM_OE_HZ} Hz con {p.PWM_BITS} bits (reloj LEDC {dat['pwm_reloj_hz'] / 1e6:.2f} MHz); "
        f"{dat['pasos_noche']:.0f} pasos por debajo del 4 % de brillo nocturno.",
        f"- GPIO de arranque usados: {dat['gpio_strapping']} (con su nivel por defecto); libres: {dat['gpio_libres']}.",
        "",
    ]
    if kicad:
        lineas += ["## KiCad", "", "| Tarjeta | Piezas | Redes | ERC | Esquemático = netlist |", "|---|---|---|---|---|"]
        for placa, _ in TARJETAS:
            r = kicad[placa]
            lineas.append(f"| {placa} | {r['piezas']} | {r['redes']} | {r.get('erc') or 'sin errores'} | "
                          f"{'sí' if not r.get('diferencias_esquematico') else 'NO'} |")
        lineas += ["", "| PCB | Ruteo | DRC | Conexiones sin rutear |", "|---|---|---|---|"]
        for nombre, clave in PCBS:
            d = kicad[clave]
            lineas.append(f"| {nombre} | {d['ruteo']} (Freerouting, revisar a mano) | "
                          f"{d['drc']['violaciones'] or 'sin errores'} | {d['drc']['sin_rutear']} |")
        lineas.append("")
    lineas += ["## Verificaciones", "", "| Grupo | Verificación | Valor | Límite | Unidad | Cumple | Nota |",
               "|---|---|---|---|---|---|---|"]
    fallas = 0
    for grupo, (_, checks) in resultados.items():
        for c in checks:
            fallas += not c.cumple
            lineas.append(f"| {grupo} | {c.nombre} | {_fmt(c.valor)} | {_fmt(c.limite)} | {c.unidad} | "
                          f"{'Sí' if c.cumple else '**NO**'} | {c.nota} |")
    lineas += ["", f"Verificaciones que no cumplen: **{fallas}**.", ""]
    MEMORIA.parent.mkdir(parents=True, exist_ok=True)
    MEMORIA.write_text("\n".join(lineas), encoding="utf-8")
    return fallas


def main() -> int:
    resultados = ejecutar()
    kicad = None if "--sin-kicad" in sys.argv else generar_kicad("--rutear" in sys.argv)
    fallas = escribir_memoria(resultados, kicad)
    print(f"Memoria: {MEMORIA.relative_to(AQUI.parent)}")
    carpeta = SALIDA / "planos"
    carpeta.mkdir(parents=True, exist_ok=True)
    with PdfPages(carpeta / "PLANOS_FASE3_ELECTRONICA.pdf") as pdf:
        for lamina in (e01_bloques.lamina(resultados), e02_cableado.lamina(resultados)):
            print(f"Lámina: {lamina.guardar(carpeta, pdf).name}")
    errores = _fallas_kicad(kicad) if kicad else []
    for e in errores:
        print(f"KiCad: {e}")
    print(f"Verificaciones que no cumplen: {fallas}; problemas de KiCad: {len(errores)}")
    return 1 if fallas or errores else 0


if __name__ == "__main__":
    sys.exit(main())
