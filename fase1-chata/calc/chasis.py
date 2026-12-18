"""Chasis, lanza, travesaños del mástil y brazos estabilizadores."""
import params as p
from calc import Verificacion, menor_o_igual
from calc.mastil import calcular as calcular_mastil
from calc.pesos_cg import calcular as calcular_pesos


def momentos_longitudinales(masas, pasos: int = 400) -> list[tuple[float, float]]:
    """Diagrama de momento flector (x en mm, M en N·mm) del conjunto chasis + lanza en transporte.

    Modelo: viga simplemente apoyada en el eje (x=0) y en la bola, con
    voladizo trasero. Las cargas se multiplican por el factor dinámico de camino.
    """
    k = p.G * p.FACTOR_DINAMICO_CAMINO
    cargas = [(m.x, m.kg * k) for m in masas]
    total = sum(f for _, f in cargas)
    r_bola = sum(f * x for x, f in cargas) / p.X_ENGANCHE
    r_eje = total - r_bola
    reacciones = [(0.0, -r_eje), (p.X_ENGANCHE, -r_bola)]
    todas = cargas + reacciones
    x0, x1 = p.CHASIS_X_TRAS, p.X_ENGANCHE
    diagrama = []
    for i in range(pasos + 1):
        xs = x0 + (x1 - x0) * i / pasos
        # Momento de las fuerzas a la izquierda (detrás) de la sección; positivo = hogging
        m = sum(f * (xs - x) for x, f in todas if x < xs)
        diagrama.append((xs, m))
    return diagrama


def calcular() -> dict:
    pesos = calcular_pesos()
    diagrama = momentos_longitudinales(pesos["masas_transporte"])
    en_chasis = [(x, abs(m)) for x, m in diagrama if x <= p.CHASIS_X_DEL]
    en_lanza = [(x, abs(m)) for x, m in diagrama if x > p.CHASIS_X_DEL]
    x_mc, m_chasis = max(en_chasis, key=lambda t: t[1])
    x_ml, m_lanza = max(en_lanza, key=lambda t: t[1])

    mastil = calcular_mastil()
    sep = p.TRAVESANOS_MASTIL_X[1] - p.TRAVESANOS_MASTIL_X[0]
    luz_trav = p.CHASIS_ANCHO - p.LARGUERO.ancho
    f_par = mastil["momento_base_nm"] * 1000 / sep
    # Viga simplemente apoyada con la carga en el centro (conservador frente a la soldadura empotrada real)
    m_trav = f_par * luz_trav / 4

    # Brazo estabilizador en voladizo: el gato más cargado recibe el 75 % del peso
    r_gato = 0.75 * pesos["masa_total_kg"] * p.G
    m_brazo = r_gato * (p.ESTAB_EXTENSION_MAX + p.ESTAB_OFFSET_GATO)

    return {
        "tension_admisible_mpa": p.LARGUERO.material.fy / p.FACTOR_SEGURIDAD_TENSION,
        "diagrama": diagrama,
        "momento_chasis_nm": m_chasis / 1000,
        "x_momento_chasis": x_mc,
        "tension_larguero_mpa": m_chasis / (2 * p.LARGUERO.wx),
        "momento_lanza_nm": m_lanza / 1000,
        "x_momento_lanza": x_ml,
        "tension_lanza_mpa": m_lanza / (2 * p.LANZA.wx),
        "fuerza_par_mastil_n": f_par,
        "tension_travesano_mastil_mpa": m_trav / p.TRAVESANO_MASTIL.wx,
        "reaccion_gato_n": r_gato,
        "tension_brazo_estab_mpa": m_brazo / p.BRAZO_ESTAB.wx,
        "tension_camisa_estab_mpa": m_brazo / p.CAMISA_ESTAB.wx,
    }


def verificar(r: dict) -> list[Verificacion]:
    adm = r["tension_admisible_mpa"]
    return [
        menor_o_igual(f"Flexión de los largueros (factor dinámico {p.FACTOR_DINAMICO_CAMINO:g})",
                      r["tension_larguero_mpa"], adm, "MPa", f"x = {r['x_momento_chasis']:.0f} mm"),
        menor_o_igual("Flexión de la lanza en A", r["tension_lanza_mpa"], adm, "MPa",
                      f"x = {r['x_momento_lanza']:.0f} mm"),
        menor_o_igual("Flexión de los travesaños del mástil (viento extremo)",
                      r["tension_travesano_mastil_mpa"], adm, "MPa"),
        menor_o_igual("Flexión del brazo estabilizador", r["tension_brazo_estab_mpa"], adm, "MPa"),
        menor_o_igual("Flexión de la camisa del estabilizador", r["tension_camisa_estab_mpa"], adm, "MPa"),
    ]
