"""Altura de letra, caracteres por línea, distancia de lectura y tiempo de lectura."""
import params as p
from calc import Verificacion, mayor_o_igual, menor_o_igual
from matriz.fuentes import caracteres_por_linea

MINIMOS = {"urbana": p.LETRA_MIN_URBANA_MM, "carretera": p.LETRA_MIN_CARRETERA_MM}
CARACTERES_MIN = {"urbana": 8, "carretera": 6}  # MUTCD: la mayoría de los PCMS muestran 8 por línea


def analizar(f: dict) -> dict:
    altura = f["filas"] * p.PASO
    d_fhwa = altura * p.LEGIBILIDAD_FHWA_M_POR_MM
    d_danesa = altura * p.LEGIBILIDAD_DANESA_M_POR_MM
    alto_bloque = f["lineas"] * f["filas"] + (f["lineas"] - 1) * f["interlinea"]
    return {
        "altura_letra_mm": altura,
        "ancho_letra_mm": f["columnas"] * p.PASO,
        "trazo_mm": f["trazo"] * p.PASO,
        "relacion_ancho_alto": f["columnas"] / f["filas"],
        "lineas": f["lineas"],
        "caracteres_por_linea": caracteres_por_linea(f, p.MATRIZ[0]),
        "alto_bloque_px": alto_bloque,
        "distancia_fhwa_m": d_fhwa,
        "distancia_danesa_m": d_danesa,
        "tiempo_lectura_s": d_fhwa / (f["v_max_kmh"] / 3.6),
        "v_max_kmh": f["v_max_kmh"],
    }


def calcular() -> dict:
    return {f["nombre"]: analizar(f) for f in (p.FUENTE_URBANA, p.FUENTE_CARRETERA)}


def verificar(r: dict) -> list[Verificacion]:
    checks = []
    for nombre, a in r.items():
        checks += [
            mayor_o_igual(f"Altura de letra {nombre} (MUTCD)", a["altura_letra_mm"], MINIMOS[nombre], "mm"),
            menor_o_igual(f"Bloque de {a['lineas']} líneas {nombre} entra en la matriz", a["alto_bloque_px"],
                          p.MATRIZ[1], "px"),
            mayor_o_igual(f"Caracteres por línea {nombre}", a["caracteres_por_linea"], CARACTERES_MIN[nombre], "-"),
            mayor_o_igual(f"Tiempo de lectura {nombre} a {a['v_max_kmh']} km/h (FHWA, conservador)",
                          a["tiempo_lectura_s"], p.TIEMPO_LECTURA_MIN_S, "s"),
        ]
    checks.append(mayor_o_igual("Distancia de lectura en carretera (FHWA)", r["carretera"]["distancia_fhwa_m"],
                                p.DISTANCIA_LECTURA_MIN_M, "m", "Mínimo regional: manual argentino de obras"))
    return checks
