"""Compatibilidad de la pantalla con la chata: envolvente, peso y pernos del bastidor."""
import importlib.util
import json
import subprocess
import sys
from functools import cache
from pathlib import Path

import params as p
from calc import Verificacion, menor_o_igual
from calc.gabinete import calcular as calcular_gabinete

FASE1 = Path(__file__).resolve().parents[2] / "fase1-chata"
CF_PLACA = 1.2
TOLERANCIA_PESO_KG = 5.0  # memoria y planos de la chata deben mostrar el peso real de la pantalla


@cache
def params_fase1():
    """Carga fase1-chata/params.py con otro nombre: las dos fases tienen un módulo `params`."""
    if str(FASE1) not in sys.path:
        sys.path.append(str(FASE1))  # al final, para no tapar los módulos de la Fase 2
    spec = importlib.util.spec_from_file_location("params_fase1", FASE1 / "params.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def agujeros_en_gabinete() -> list[tuple[float, float, str]]:
    """Pernos del bastidor en coordenadas de la Fase 2, vistos desde el frente (y=0 en el centro)."""
    f1 = params_fase1()
    return [(-x, z - f1.PANTALLA_ALTO / 2, ubicacion) for x, z, ubicacion in f1.agujeros_bastidor_gabinete()]


@cache
def chata_con_peso_real(peso_kg: float) -> list[dict]:
    """Corre los cálculos de la Fase 1 en su propio proceso: las dos fases tienen paquetes `calc` y `params`."""
    salida = subprocess.run([sys.executable, "-m", "calc.resumen", "--pantalla-kg", f"{peso_kg:.1f}", "--json"],
                            cwd=FASE1, capture_output=True, text=True, check=True)
    return json.loads(salida.stdout)


def perno_viga_sobre_techo() -> float:
    return max(z for _, z, u in agujeros_en_gabinete() if u == "viga") - p.GABINETE_ALTO / 2


def alto_oreja() -> float:
    return p.OREJA["solape"] + perno_viga_sobre_techo() + p.OREJA["ancho"] / 2


def calcular() -> dict:
    f1 = params_fase1()
    gab = calcular_gabinete()
    agujeros = agujeros_en_gabinete()
    fuerza_viento = 0.5 * p.DENSIDAD_AIRE * (p.V_VIENTO_DISENO_KMH / 3.6) ** 2 * CF_PLACA * \
        p.GABINETE_ANCHO * p.GABINETE_ALTO / 1e6
    peso_n = gab["peso_kg"] * 9.81
    corte_perno = (fuerza_viento**2 + peso_n**2) ** 0.5 / len(agujeros)
    return {
        "envolvente_fase1": (f1.PANTALLA_ANCHO, f1.PANTALLA_ALTO, f1.PANTALLA_PROF),
        "envolvente_fase2": (p.GABINETE_ANCHO, p.GABINETE_ALTO, p.GABINETE_PROF),
        "peso_fase1_kg": f1.PANTALLA_KG,
        "peso_kg": gab["peso_kg"],
        "chata_con_peso_real": chata_con_peso_real(round(gab["peso_kg"], 1)),
        "agujeros": agujeros,
        "pernos_en_refuerzo": sum(1 for x, _, u in agujeros if u == "poste" and abs(x) in map(abs, p.REFUERZOS_X)),
        "pernos_poste": sum(1 for _, _, u in agujeros if u == "poste"),
        "perno_viga_sobre_techo_mm": perno_viga_sobre_techo(),
        "alto_oreja_mm": alto_oreja(),
        "fuerza_viento_n": fuerza_viento,
        "corte_perno_n": corte_perno,
        "corte_adm_perno_n": 0.4 * p.FU_PERNO_8_8 * p.M10_AS_MM2 / p.FACTOR_SEGURIDAD,
    }


def verificar(r: dict) -> list[Verificacion]:
    return [
        Verificacion("Envolvente igual a la de la Fase 1", 0, 0, "mm", r["envolvente_fase1"] == r["envolvente_fase2"],
                     f"{r['envolvente_fase2']}"),
        menor_o_igual("Diferencia con el peso de pantalla de fase1-chata/params.py",
                      abs(r["peso_kg"] - r["peso_fase1_kg"]), TOLERANCIA_PESO_KG, "kg",
                      "Si no cumple, actualizar PANTALLA_KG y regenerar la Fase 1"),
        Verificacion("Pernos de los postes sobre refuerzos", r["pernos_en_refuerzo"], r["pernos_poste"], "-",
                     r["pernos_en_refuerzo"] == r["pernos_poste"]),
        Verificacion("Perno de la viga sobre el techo: lleva oreja", r["perno_viga_sobre_techo_mm"], 0, "mm",
                     r["perno_viga_sobre_techo_mm"] > 0, f"Oreja de {r['alto_oreja_mm']:.0f} mm de alto"),
        menor_o_igual("Corte por perno M10 8.8 (viento 100 km/h + peso)", r["corte_perno_n"], r["corte_adm_perno_n"], "N"),
    ] + [Verificacion(f"Chata con la pantalla de {r['peso_kg']:.0f} kg: {c['nombre']}", c["valor"], c["limite"],
                      c["unidad"], c["cumple"], c["nota"]) for c in r["chata_con_peso_real"]]
