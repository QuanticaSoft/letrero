"""Masas, centro de gravedad, carga en la lanza y alturas."""
from dataclasses import dataclass

import params as p
from calc import Verificacion, mayor_o_igual, menor_o_igual


@dataclass(frozen=True)
class MasaPuntual:
    codigo: str
    kg: float
    x: float
    y: float
    z: float


def masas(z_inf_pantalla: float) -> list[MasaPuntual]:
    resultado = []
    for pieza in p.piezas_estructurales() + p.componentes_comprados():
        x, y, z = pieza.cg
        if pieza.movil:
            z = p.z_movil(pieza.codigo, z_inf_pantalla)
        resultado.append(MasaPuntual(pieza.codigo, pieza.kg_total, x, y, z))
    return resultado


def centro_gravedad(lista: list[MasaPuntual]) -> tuple[float, float, float, float]:
    total = sum(m.kg for m in lista)
    cg = [sum(m.kg * getattr(m, eje) for m in lista) / total for eje in "xyz"]
    return total, *cg


def altura_transporte() -> float:
    tope = p.Z_TOPE_INT_TRANSP
    return tope + p.SOLAR_ALTURA_SOBRE_TOPE + p.SOLAR_MARCO.alto / 2 + p.PANEL_SOLAR_DIM[2]


def carga_lanza(kg_total: float, x_cg: float) -> float:
    """Reacción en la bola con el remolque nivelado. Los apoyos son el eje (x=0) y el enganche."""
    return kg_total * x_cg / p.X_ENGANCHE


def calcular() -> dict:
    transp = masas(p.PANTALLA_Z_INF_TRANSPORTE)
    oper = masas(p.PANTALLA_Z_INF_OPERACION)
    kg, xg, yg, zg = centro_gravedad(transp)
    _, xo, yo, zo = centro_gravedad(oper)
    lanza_kg = carga_lanza(kg, xg)
    return {
        "masa_total_kg": kg,
        "cg_transporte": (xg, yg, zg),
        "cg_operacion": (xo, yo, zo),
        "carga_lanza_kg": lanza_kg,
        "carga_lanza_frac": lanza_kg / kg,
        "carga_eje_kg": kg - lanza_kg,
        "altura_transporte": altura_transporte(),
        "altura_libre_pantalla": p.PANTALLA_Z_INF_OPERACION,
        "masa_movil_kg": sum(m.kg for m, pz in zip(oper, p.piezas_estructurales() + p.componentes_comprados())
                             if pz.movil),
        "masas_transporte": transp,
    }


def verificar(r: dict) -> list[Verificacion]:
    return [
        menor_o_igual("Peso bruto", r["masa_total_kg"], p.PESO_BRUTO_MAX_KG, "kg",
                      "Con freno de inercia" if p.FRENO_INERCIA else "Sin freno"),
        Verificacion("Freno de inercia cuando el peso pasa de 750 kg", r["masa_total_kg"],
                     p.PESO_SIN_FRENO_MAX_KG, "kg",
                     p.FRENO_INERCIA or r["masa_total_kg"] <= p.PESO_SIN_FRENO_MAX_KG,
                     "Freno incluido" if p.FRENO_INERCIA else "Sin freno"),
        mayor_o_igual("Carga en la lanza (mín.)", r["carga_lanza_frac"] * 100, p.CARGA_LANZA_MIN * 100, "%"),
        menor_o_igual("Carga en la lanza (máx.)", r["carga_lanza_frac"] * 100, p.CARGA_LANZA_MAX * 100, "%"),
        menor_o_igual("Carga en el eje", r["carga_eje_kg"], p.EJE_CAPACIDAD_KG, "kg"),
        menor_o_igual("Altura de transporte", r["altura_transporte"], p.ALTURA_TRANSPORTE_MAX, "mm"),
        mayor_o_igual("Altura libre de la pantalla en operación", r["altura_libre_pantalla"],
                      p.ALTURA_LIBRE_PANTALLA_MIN, "mm"),
    ]
