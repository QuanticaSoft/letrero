"""Regenera todo lo de la Fase 1: memoria de cálculo, planos (PDF + DXF), archivos CNC y BOM.

Uso:  ../.venv/bin/python build.py
"""
import sys
from datetime import date
from pathlib import Path

from matplotlib.backends.backend_pdf import PdfPages

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import bom
import params as p
from calc.resumen import ejecutar
from planos import (l01_conjunto, l02_chasis, l03_lanza_enganche, l04_mastil_giro_winche,
                    l05_bastidor_pantalla_solar, l06_cajon_baterias, l07_gatos_luces)

AQUI = Path(__file__).parent
SALIDA = AQUI / "salida"
MEMORIA = AQUI.parent / "docs" / "fase1" / "memoria-calculo.md"
LAMINAS = [l01_conjunto, l02_chasis, l03_lanza_enganche, l04_mastil_giro_winche,
           l05_bastidor_pantalla_solar, l06_cajon_baterias, l07_gatos_luces]


def _fmt(v) -> str:
    if isinstance(v, float):
        return f"{v:,.2f}".replace(",", " ")
    if isinstance(v, tuple):
        return " / ".join(f"{x:.0f}" for x in v)
    return str(v)


def escribir_memoria(resultados) -> int:
    fallas = 0
    lineas = [
        "# Memoria de cálculo: Fase 1, chata",
        "",
        f"> Generada por `fase1-chata/build.py` el {date.today():%d/%m/%Y}. No editar a mano: "
        "cambiar `params.py` y regenerar.",
        "",
        "Criterios y supuestos: ver [criterios.md](criterios.md).",
        "",
        "## Resumen de verificaciones",
        "",
        "| Grupo | Verificación | Valor | Límite | Unidad | Estado | Nota |",
        "|---|---|---:|---:|---|---|---|",
    ]
    for titulo, (_, checks) in resultados.items():
        for c in checks:
            fallas += not c.cumple
            estado = "✅ Cumple" if c.cumple else "❌ NO CUMPLE"
            lineas.append(f"| {titulo} | {c.nombre} | {c.valor:.2f} | {c.limite:.2f} | {c.unidad} | {estado} | {c.nota} |")
    omitir = {"masas_transporte", "diagrama", "areas", "poligono_apoyo"}
    for titulo, (r, _) in resultados.items():
        lineas += ["", f"## {titulo}", "", "| Resultado | Valor |", "|---|---:|"]
        lineas += [f"| `{k}` | {_fmt(v)} |" for k, v in r.items() if k not in omitir]
        if "areas" in r:
            lineas += ["", "Áreas expuestas al viento (pantalla elevada):", "",
                       "| Elemento | Área (m²) | Cf | Altura del centro (mm) |", "|---|---:|---:|---:|"]
            lineas += [f"| {a.nombre} | {a.area_m2:.2f} | {a.cf} | {a.z_centro:.0f} |" for a in r["areas"]]
    lineas += ["", "## Masas (transporte)", "", "| Código | kg | x | y | z |", "|---|---:|---:|---:|---:|"]
    masas = resultados["Pesos y centro de gravedad"][0]["masas_transporte"]
    lineas += [f"| {m.codigo} | {m.kg:.1f} | {m.x:.0f} | {m.y:.0f} | {m.z:.0f} |"
               for m in sorted(masas, key=lambda m: -m.kg)]
    MEMORIA.parent.mkdir(parents=True, exist_ok=True)
    MEMORIA.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    return fallas


def main() -> int:
    resultados = ejecutar()
    fallas = escribir_memoria(resultados)
    print(f"Memoria de cálculo: {MEMORIA.relative_to(AQUI.parent)}  ({fallas} verificaciones sin cumplir)")

    carpeta = SALIDA / "planos"
    with PdfPages(carpeta / "PLANOS_FASE1_CHATA.pdf") as conjunto:
        for modulo in LAMINAS:
            base = modulo.dibujar().guardar(carpeta, conjunto)
            print(f"Lámina: {base.name}.pdf / .dxf")
    for ruta in l06_cajon_baterias.exportar_cnc(carpeta):
        print(f"CNC: {ruta.name}")
    for ruta in bom.escribir(SALIDA):
        print(f"BOM: {ruta.name}")
    print(f"Peso estimado: {resultados['Pesos y centro de gravedad'][0]['masa_total_kg']:.0f} kg "
          f"(límite {p.PESO_BRUTO_MAX_KG} kg)")
    return 1 if fallas else 0


if __name__ == "__main__":
    sys.exit(main())
