"""Genera todo lo de la Fase 2: memoria de cálculo, planos, catálogo de mensajes y mapas de bits.

Uso:  ../.venv/bin/python build.py
"""
import sys
from datetime import date
from pathlib import Path

from matplotlib.backends.backend_pdf import PdfPages

import params as p
from calc.acople_fase1 import agujeros_en_gabinete
from calc.resumen import ejecutar
from matriz import vista
from planos import p01_gabinete, p02_modulo, p03_distribucion

AQUI = Path(__file__).parent
SALIDA = AQUI / "salida"
MEMORIA = AQUI.parent / "docs" / "fase2" / "memoria-calculo.md"


def _fmt(v) -> str:
    return f"{v:.2f}" if isinstance(v, float) else str(v)


def escribir_memoria(resultados) -> int:
    leg = resultados["Legibilidad"][0]
    opt = resultados["Brillo y consumo"][0]
    gab = resultados["Gabinete"][0]
    lineas = [
        "# Fase 2: memoria de cálculo de la pantalla",
        "",
        f"Generada por `fase2-pantalla/build.py` el {date.today():%d/%m/%Y}. No editar a mano: "
        "los valores salen de `fase2-pantalla/params.py`.",
        "",
        "## Matriz",
        "",
        f"- Paso P{p.PASO:g}; matriz de {p.MATRIZ[0]} x {p.MATRIZ[1]} = {p.PIXELES} píxeles, "
        f"{p.PIXELES * p.LEDS_POR_PIXEL} LED ámbar ({p.CADENAS_POR_PIXEL} cadenas de {p.LEDS_POR_CADENA} por píxel; "
        "el prototipo monta una).",
        f"- {p.MODULOS[0]} x {p.MODULOS[1]} = {p.MODULOS[0] * p.MODULOS[1]} módulos de "
        f"{p.MODULO_MM[0]:.0f} x {p.MODULO_MM[1]:.0f} mm ({p.MODULO_PX[0]} x {p.MODULO_PX[1]} px).",
        f"- Área activa de {p.AREA_ACTIVA[0]:.0f} x {p.AREA_ACTIVA[1]:.0f} mm en un gabinete de "
        f"{p.GABINETE_ANCHO} x {p.GABINETE_ALTO} x {p.GABINETE_PROF} mm.",
        "",
        "## Legibilidad",
        "",
        "| Fuente | Líneas x caracteres | Letra (mm) | Trazo (mm) | Lectura FHWA (m) | Lectura estudio danés (m) | "
        "Tiempo de lectura (s) a v máx. |",
        "|---|---|---|---|---|---|---|",
    ]
    for nombre, a in leg.items():
        lineas.append(f"| {nombre} | {a['lineas']} x {a['caracteres_por_linea']} | {a['altura_letra_mm']:.0f} | "
                      f"{a['trazo_mm']:.0f} | {a['distancia_fhwa_m']:.0f} | {a['distancia_danesa_m']:.0f} | "
                      f"{a['tiempo_lectura_s']:.1f} a {a['v_max_kmh']} km/h |")
    lineas += [
        "",
        "## Brillo y consumo",
        "",
        f"- Objetivo de {p.LUMINANCIA_OBJETIVO_CD_M2} cd/m² tras una ventana que transmite "
        f"{p.TRANSMISION_POLICARBONATO:.0%}: {opt['intensidad_pixel_cd']:.2f} cd por píxel, "
        f"{opt['intensidad_led_cd']:.2f} cd por LED, {opt['corriente_led_ma']:.1f} mA por LED.",
        f"- Píxeles encendidos en el catálogo: {opt['fraccion_encendida_media']:.0%} de media, "
        f"{opt['fraccion_encendida_max']:.0%} como máximo.",
        f"- Potencia con todo encendido al 100 %: {opt['potencia_pico_w']:.0f} W. "
        f"Por columna: {opt['potencia_columna_w']:.0f} W, {opt['corriente_columna_24v_a']:.1f} A en su bus de 24 V.",
        f"- Mensaje más cargado del catálogo, a pleno sol: {opt['potencia_mensaje_max_w']:.0f} W.",
        "",
        "| Período | Horas | Brillo | Potencia media (W) |",
        "|---|---|---|---|",
    ]
    for nombre, h, brillo, w in opt["perfil_potencia"]:
        lineas.append(f"| {nombre} | {h:g} | {brillo:.0%} | {w:.0f} |")
    lineas += [
        "",
        f"**Energía diaria: {opt['energia_total_wh_dia']:.0f} Wh** "
        f"({opt['energia_led_wh_dia']:.0f} Wh de LED + {opt['energia_control_wh_dia']:.0f} Wh de control). "
        "Es el dato de entrada de la Fase 4.",
        "",
        "## Gabinete",
        "",
        f"- Ventana: presión de {gab['presion_mpa'] * 1e6:.0f} Pa a {p.V_VIENTO_DISENO_KMH} km/h; paño de "
        f"{gab['panel_mm'][0]:.0f} x {gab['panel_mm'][1]:.0f} mm entre montantes; tensión de "
        f"{gab['tension_pc_mpa']:.1f} MPa y flecha de {gab['flecha_pc_mm']:.1f} mm (Roark, placa apoyada).",
        f"- Espacio libre entre la visera y la ventana: {gab['holgura_visera_ventana_mm']:.1f} mm.",
        "",
        "| Componente | kg |",
        "|---|---|",
    ]
    lineas += [f"| {n} | {kg:.1f} |" for n, kg in gab["desglose_peso"].items()]
    lineas += [f"| **Total** | **{gab['peso_kg']:.1f}** |", "", "## Verificaciones", "",
               "| Grupo | Verificación | Valor | Límite | Unidad | Cumple | Nota |", "|---|---|---|---|---|---|---|"]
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
    fallas = escribir_memoria(resultados)
    print(f"Memoria: {MEMORIA.relative_to(AQUI.parent)}")
    carpeta = SALIDA / "planos"
    with PdfPages(carpeta / "PLANOS_FASE2_PANTALLA.pdf") as pdf:
        for lamina in (p01_gabinete.lamina(agujeros_en_gabinete()), p02_modulo.lamina(), p03_distribucion.lamina()):
            print(f"Lámina: {lamina.guardar(carpeta, pdf).name}")
    png, pdf_msj = vista.catalogo(SALIDA / "mensajes")
    print(f"Mensajes: {png.name}, {pdf_msj.name}")
    for ruta in vista.exportar_json(SALIDA / "firmware"):
        print(f"Firmware: {ruta.name}")
    peso = resultados["Gabinete"][0]["peso_kg"]
    energia = resultados["Brillo y consumo"][0]["energia_total_wh_dia"]
    print(f"Peso de la pantalla: {peso:.1f} kg; energía diaria: {energia:.0f} Wh")
    print(f"Verificaciones que no cumplen: {fallas}")
    return 1 if fallas else 0


if __name__ == "__main__":
    sys.exit(main())
