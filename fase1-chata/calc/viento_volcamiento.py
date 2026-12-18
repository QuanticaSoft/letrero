"""Viento sobre la pantalla elevada y estabilidad al vuelco sobre los 4 gatos.

Supuestos:
- La pantalla puede girar 360°, así que el viento siempre actúa sobre toda su
  área y desde la dirección más desfavorable.
- Solo apoyan los 4 gatos con los brazos extendidos. No se cuentan la rueda
  jockey ni las ruedas, lo que deja el cálculo del lado conservador.
- Se usa la densidad del aire a nivel del mar. En el altiplano la presión
  real es un ~30 % menor.
"""
from dataclasses import dataclass
from math import cos, radians, sin

import params as p
from calc import Verificacion, mayor_o_igual
from calc.pesos_cg import centro_gravedad, masas


@dataclass(frozen=True)
class AreaViento:
    nombre: str
    area_m2: float
    cf: float
    z_centro: float  # mm


def presion_dinamica(v_kmh: float) -> float:
    v = v_kmh / 3.6
    return 0.5 * p.DENSIDAD_AIRE * v**2  # Pa


def areas_expuestas(z_inf_pantalla: float, inclinacion_solar_grados: float) -> list[AreaViento]:
    tope = p.z_tope_mastil_int(z_inf_pantalla)
    area_solar = (p.SOLAR_ARREGLO_ANCHO * p.SOLAR_ARREGLO_LARGO / 1e6) * sin(radians(inclinacion_solar_grados))
    z_ext_libre = (p.Z_MASTIL_EXT_INF, min(p.Z_MASTIL_EXT_SUP, z_inf_pantalla))
    z_int_libre = (p.Z_MASTIL_EXT_SUP, z_inf_pantalla)
    areas = [
        AreaViento("Pantalla", p.PANTALLA_ANCHO * p.PANTALLA_ALTO / 1e6, p.CF_PLACA,
                   z_inf_pantalla + p.PANTALLA_ALTO / 2),
        AreaViento("Arreglo solar (proyectado)", area_solar, p.CF_PLACA, tope + p.SOLAR_ALTURA_SOBRE_TOPE),
        AreaViento("Cajón de baterías", (p.CAJON_X[1] - p.CAJON_X[0]) * p.CAJON_ALTO / 1e6, p.CF_PLACA,
                   p.CAJON_RIEL_Z + p.CAJON_ALTO / 2),
    ]
    if z_ext_libre[1] > z_ext_libre[0]:
        areas.append(AreaViento("Mástil exterior expuesto",
                                p.MASTIL_EXT.ancho * (z_ext_libre[1] - z_ext_libre[0]) / 1e6,
                                p.CF_TUBO_CUADRADO, sum(z_ext_libre) / 2))
    if z_int_libre[1] > z_int_libre[0]:
        areas.append(AreaViento("Mástil interior expuesto",
                                p.MASTIL_INT.ancho * (z_int_libre[1] - z_int_libre[0]) / 1e6,
                                p.CF_TUBO_CUADRADO, sum(z_int_libre) / 2))
    return areas


def fuerzas(v_kmh: float, z_inf_pantalla: float, inclinacion_solar: float) -> list[tuple[AreaViento, float]]:
    q = presion_dinamica(v_kmh)
    return [(a, q * a.cf * a.area_m2) for a in areas_expuestas(z_inf_pantalla, inclinacion_solar)]


def momento_vuelco(v_kmh: float, z_inf_pantalla: float, inclinacion_solar: float) -> tuple[float, float]:
    """Devuelve (fuerza total en N, momento respecto del suelo en N·m)."""
    lista = fuerzas(v_kmh, z_inf_pantalla, inclinacion_solar)
    f = sum(fi for _, fi in lista)
    m = sum(fi * a.z_centro / 1000 for a, fi in lista)
    return f, m


def poligono_apoyo() -> list[tuple[float, float]]:
    y = p.Y_GATO_DESPLEGADO
    return [(p.ESTAB_X_TRAS[0], y), (p.ESTAB_X_TRAS[1], -y), (p.ESTAB_X_DEL[1], -y), (p.ESTAB_X_DEL[0], y)]


def brazo_estabilizador(cg_xy: tuple[float, float], angulo_grados: float) -> float:
    """Distancia horizontal (mm) del CG a la línea de vuelco cuando el viento sopla hacia `angulo`."""
    d = (cos(radians(angulo_grados)), sin(radians(angulo_grados)))
    return max((vx - cg_xy[0]) * d[0] + (vy - cg_xy[1]) * d[1] for vx, vy in poligono_apoyo())


def factor_vuelco(v_kmh: float, inclinacion_solar: float) -> tuple[float, float]:
    """Devuelve (FS mínimo, ángulo crítico del viento en grados)."""
    kg, xg, yg, _ = centro_gravedad(masas(p.PANTALLA_Z_INF_OPERACION))
    _, m_vuelco = momento_vuelco(v_kmh, p.PANTALLA_Z_INF_OPERACION, inclinacion_solar)
    peso = kg * p.G
    return min((peso * brazo_estabilizador((xg, yg), a) / 1000 / m_vuelco, a) for a in range(0, 360, 5))


def calcular() -> dict:
    inc = p.SOLAR_INCLINACION_OPER_GRADOS
    f_op, m_op = momento_vuelco(p.V_VIENTO_OPERACION_KMH, p.PANTALLA_Z_INF_OPERACION, inc)
    f_ex, m_ex = momento_vuelco(p.V_VIENTO_EXTREMO_KMH, p.PANTALLA_Z_INF_OPERACION, inc)
    fs_op, ang_op = factor_vuelco(p.V_VIENTO_OPERACION_KMH, inc)
    fs_ex, ang_ex = factor_vuelco(p.V_VIENTO_EXTREMO_KMH, inc)
    return {
        "q_operacion_pa": presion_dinamica(p.V_VIENTO_OPERACION_KMH),
        "q_extremo_pa": presion_dinamica(p.V_VIENTO_EXTREMO_KMH),
        "areas": areas_expuestas(p.PANTALLA_Z_INF_OPERACION, inc),
        "fuerza_operacion_n": f_op,
        "momento_operacion_nm": m_op,
        "fuerza_extremo_n": f_ex,
        "momento_extremo_nm": m_ex,
        "fs_operacion": fs_op,
        "angulo_critico_operacion": ang_op,
        "fs_extremo": fs_ex,
        "angulo_critico_extremo": ang_ex,
        "poligono_apoyo": poligono_apoyo(),
    }


def verificar(r: dict) -> list[Verificacion]:
    return [
        mayor_o_igual(f"FS al vuelco con {p.V_VIENTO_OPERACION_KMH} km/h", r["fs_operacion"],
                      p.FS_VUELCO_OPERACION, "-", f"Ángulo crítico: {r['angulo_critico_operacion']}°"),
        mayor_o_igual(f"FS al vuelco con {p.V_VIENTO_EXTREMO_KMH} km/h", r["fs_extremo"],
                      p.FS_VUELCO_EXTREMO, "-", "Por encima de este viento hay que bajar la pantalla"),
    ]
