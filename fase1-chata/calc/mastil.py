"""Mástil telescópico: flexión, flecha, solape, pasadores, winche y cable."""
from math import pi

import params as p
from calc import Verificacion, mayor_o_igual, menor_o_igual
from calc.pesos_cg import calcular as calcular_pesos
from calc.viento_volcamiento import fuerzas
from perfiles import E_ACERO, SAE_1045

EXCENTRICIDAD_VIENTO = 0.2  # fracción del ancho de la pantalla (presión asimétrica)


def momento_en(z_seccion: float, lista_fuerzas) -> tuple[float, float]:
    """Cortante (N) y momento (N·mm) en z_seccion debidos a las cargas que están por encima."""
    v = sum(f for a, f in lista_fuerzas if a.z_centro > z_seccion)
    m = sum(f * (a.z_centro - z_seccion) for a, f in lista_fuerzas if a.z_centro > z_seccion)
    return v, m


def _cargas_sobre_mastil(v_kmh: float):
    lista = fuerzas(v_kmh, p.PANTALLA_Z_INF_OPERACION, p.SOLAR_INCLINACION_OPER_GRADOS)
    return [(a, f) for a, f in lista if a.nombre != "Cajón de baterías"]


def flecha_punta(v_kmh: float, pasos: int = 2000) -> float:
    """Flecha en el tope del mástil, por el método de área de momentos.

    En la zona de solape solo se cuenta la inercia del tubo exterior (conservador).
    """
    cargas = _cargas_sobre_mastil(v_kmh)
    z0, z1 = p.Z_MASTIL_EXT_INF, p.Z_TOPE_INT_OPER
    dz = (z1 - z0) / pasos
    flecha = 0.0
    for i in range(pasos):
        z = z0 + (i + 0.5) * dz
        _, m = momento_en(z, cargas)
        inercia = p.MASTIL_EXT.ix if z < p.Z_MASTIL_EXT_SUP else p.MASTIL_INT.ix
        flecha += m / (E_ACERO * inercia) * (z1 - z) * dz
    return flecha


def calcular() -> dict:
    adm = p.MASTIL_EXT.material.fy / p.FACTOR_SEGURIDAD_TENSION
    cargas_ex = _cargas_sobre_mastil(p.V_VIENTO_EXTREMO_KMH)

    v_base, m_base = momento_en(p.Z_MASTIL_EXT_INF, cargas_ex)
    _, m_solape = momento_en(p.Z_MASTIL_EXT_SUP, cargas_ex)
    solape = p.Z_MASTIL_EXT_SUP - (p.Z_TOPE_INT_OPER - p.MASTIL_INT_LARGO)
    reaccion_pastilla = m_solape / solape + v_base

    # El pasador de giro resiste la torsión de la presión asimétrica sobre la pantalla
    f_pantalla = next(f for a, f in cargas_ex if a.nombre == "Pantalla")
    torsion = f_pantalla * EXCENTRICIDAD_VIENTO * p.PANTALLA_ANCHO  # N·mm
    corte_pasador_giro = torsion / (p.PCD_DISCO_GIRO / 2)
    area_pasador = pi * p.PASADOR_DIAM**2 / 4

    pesos = calcular_pesos()
    masa_movil = pesos["masa_movil_kg"]
    peso_movil_dinamico = masa_movil * p.G * p.FACTOR_DINAMICO_CAMINO
    tau_adm_pasador = 0.4 * SAE_1045.fy

    altura_libre = p.Z_TOPE_INT_OPER - p.Z_MASTIL_EXT_INF
    return {
        "tension_admisible_mpa": adm,
        "cortante_base_n": v_base,
        "momento_base_nm": m_base / 1000,
        "tension_base_mpa": m_base / p.MASTIL_EXT.wx,
        "momento_solape_nm": m_solape / 1000,
        "tension_interior_mpa": m_solape / p.MASTIL_INT.wx,
        "tension_camisa_giro_mpa": m_base / p.CAMISA_GIRO.wx,
        "solape_mm": solape,
        "reaccion_pastilla_n": reaccion_pastilla,
        "flecha_operacion_mm": flecha_punta(p.V_VIENTO_OPERACION_KMH),
        "flecha_admisible_mm": altura_libre * p.DEFLEXION_MASTIL_MAX_RATIO,
        "torsion_nm": torsion / 1000,
        "tau_pasador_giro_mpa": corte_pasador_giro / area_pasador,
        # Doble corte: el pasador atraviesa las dos paredes del mástil
        "tau_pasador_altura_mpa": peso_movil_dinamico / (2 * area_pasador),
        "tau_adm_pasador_mpa": tau_adm_pasador,
        "masa_movil_kg": masa_movil,
        "fs_winche": p.WINCHE_CAPACIDAD_KG / masa_movil,
        "fs_cable": p.CABLE_ROTURA_KG / masa_movil,
    }


def verificar(r: dict) -> list[Verificacion]:
    adm = r["tension_admisible_mpa"]
    return [
        menor_o_igual(f"Flexión del mástil exterior en la base ({p.V_VIENTO_EXTREMO_KMH} km/h)",
                      r["tension_base_mpa"], adm, "MPa"),
        menor_o_igual("Flexión del mástil interior en el solape", r["tension_interior_mpa"], adm, "MPa"),
        menor_o_igual("Flexión de la camisa de giro", r["tension_camisa_giro_mpa"], adm, "MPa"),
        mayor_o_igual("Solape del mástil en operación", r["solape_mm"], p.SOLAPE_MIN_MASTIL, "mm"),
        menor_o_igual(f"Flecha en la punta ({p.V_VIENTO_OPERACION_KMH} km/h)", r["flecha_operacion_mm"],
                      r["flecha_admisible_mm"], "mm"),
        menor_o_igual("Corte del pasador de giro", r["tau_pasador_giro_mpa"], r["tau_adm_pasador_mpa"], "MPa"),
        menor_o_igual("Corte del pasador de altura (carga dinámica)", r["tau_pasador_altura_mpa"],
                      r["tau_adm_pasador_mpa"], "MPa"),
        mayor_o_igual("FS del winche", r["fs_winche"], p.FS_WINCHE_MIN, "-"),
        mayor_o_igual("FS del cable", r["fs_cable"], p.FS_CABLE_MIN, "-"),
    ]
