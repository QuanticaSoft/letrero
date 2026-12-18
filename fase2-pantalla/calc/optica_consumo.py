"""Brillo requerido por píxel y por LED, y consumo eléctrico. Son los datos de entrada de la Fase 4.

Modelo (rev. B): cada píxel tiene CADENAS_POR_PIXEL cadenas de LEDS_POR_CADENA LED en serie,
cada una en un canal de corriente constante, alimentadas a TENSION_LED_V por el buck del módulo. La atenuación por PWM es
lineal: la corriente media es proporcional al brillo.
"""
import params as p
from calc import Verificacion, menor_o_igual
from matriz.mensajes import CATALOGO, componer


def fraccion_encendida() -> tuple[float, float]:
    fracciones = [componer(m).encendidos() / p.PIXELES for m in CATALOGO]
    return sum(fracciones) / len(fracciones), max(fracciones)


def calcular() -> dict:
    paso_m = p.PASO / 1000
    i_pixel = p.LUMINANCIA_OBJETIVO_CD_M2 * paso_m**2 / p.TRANSMISION_POLICARBONATO
    i_led = i_pixel / p.LEDS_POR_PIXEL
    corriente_ma = p.LED_CORRIENTE_NOMINAL_MA * i_led / p.LED_INTENSIDAD_NOMINAL_CD
    w_pixel = p.CADENAS_POR_PIXEL * p.TENSION_LED_V * corriente_ma / 1000 / p.EFICIENCIA_CONVERTIDOR
    media, maxima = fraccion_encendida()

    w_pico = p.PIXELES * w_pixel  # todos los píxeles al 100 % (prueba de pantalla)
    px_modulo = p.MODULO_PX[0] * p.MODULO_PX[1]
    w_modulo_salida = px_modulo * p.CADENAS_POR_PIXEL * p.TENSION_LED_V * corriente_ma / 1000
    w_columna_salida = p.MODULOS[1] * w_modulo_salida
    w_mensaje_max = p.PIXELES * maxima * w_pixel
    energia_led = sum(h * brillo * media * p.PIXELES * w_pixel for _, h, brillo in p.PERFIL_BRILLO)
    energia_control = 24 * p.CONSUMO_CONTROL_W
    perfil = [(n, h, b, b * media * p.PIXELES * w_pixel + p.CONSUMO_CONTROL_W) for n, h, b in p.PERFIL_BRILLO]
    return {
        "intensidad_pixel_cd": i_pixel,
        "intensidad_led_cd": i_led,
        "corriente_led_ma": corriente_ma,
        "potencia_pixel_w": w_pixel,
        "leds_totales": p.PIXELES * p.LEDS_POR_PIXEL,
        "fraccion_encendida_media": media,
        "fraccion_encendida_max": maxima,
        "potencia_pico_w": w_pico,
        "potencia_mensaje_max_w": w_mensaje_max + p.CONSUMO_CONTROL_W,
        "potencia_modulo_w": w_modulo_salida,
        "corriente_modulo_a": px_modulo * p.CADENAS_POR_PIXEL * corriente_ma / 1000,
        "corriente_buck_a": px_modulo * corriente_ma / 1000,
        "corriente_columna_24v_a": w_columna_salida / p.EFICIENCIA_CONVERTIDOR / 24,
        "potencia_columna_w": w_columna_salida,
        "tension_cadena_v": p.LEDS_POR_CADENA * p.LED_VF_MAX + p.CAIDA_DRIVER_V,
        "energia_led_wh_dia": energia_led,
        "energia_control_wh_dia": energia_control,
        "energia_total_wh_dia": energia_led + energia_control,
        "perfil_potencia": perfil,
        "horas_perfil": sum(h for _, h, _ in p.PERFIL_BRILLO),
    }


def verificar(r: dict) -> list[Verificacion]:
    return [
        menor_o_igual("Corriente por LED para el brillo objetivo", r["corriente_led_ma"],
                      p.LED_CORRIENTE_NOMINAL_MA, "mA", f"Objetivo {p.LUMINANCIA_OBJETIVO_CD_M2} cd/m² tras el policarbonato"),
        Verificacion("El perfil de brillo suma 24 h", r["horas_perfil"], 24, "h", r["horas_perfil"] == 24),
        menor_o_igual("Corriente de cada buck de 6 V del módulo (128 canales)", r["corriente_buck_a"],
                      p.BUCK_MODULO_A * p.MARGEN_BUCK, "A", f"{r['potencia_columna_w']:.0f} W por columna al 100 %"),
        menor_o_igual("Tensión necesaria de la cadena (2 LED a Vf máx. + driver)", r["tension_cadena_v"],
                      p.TENSION_LED_V, "V"),
    ]
