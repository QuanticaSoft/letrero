"""Genera la PCB del módulo con el Python de KiCad, corre el DRC y resume el resultado."""
import json
import subprocess
from collections import Counter
from pathlib import Path

import params as p
from circuitos import base
from pcb.colocacion import plan

AQUI = Path(__file__).resolve().parent


def solapes(piezas: dict) -> list[tuple[str, str]]:
    traseras = [(r, d["rect"]) for r, d in piezas.items() if d["lado"] == "B"]
    malos = []
    for i, (ra, a) in enumerate(traseras):
        for rb, b in traseras[i + 1:]:
            if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                malos.append((ra, rb))
    return malos


def fuera_del_borde(piezas: dict) -> list[str]:
    ancho, alto = p.MODULO_MM
    return [r for r, d in piezas.items()
            if d["rect"][0] < -ancho / 2 or d["rect"][2] > ancho / 2 or d["rect"][1] < -alto / 2 or d["rect"][3] > alto / 2]


def drc(pcb: Path) -> dict:
    reporte = pcb.with_suffix(".drc.json")
    subprocess.run([str(base.kicad_cli()), "pcb", "drc", "--format", "json", "--severity-error",
                    "-o", str(reporte), str(pcb)], check=True, capture_output=True)
    datos = json.loads(reporte.read_text(encoding="utf-8"))
    tipos = Counter(v["type"] for v in datos.get("violations", []))
    return {"violaciones": dict(tipos), "sin_rutear": len(datos.get("unconnected_items", []))}


def generar() -> dict:
    carpeta = base.SALIDA_KICAD / "modulo"
    conect = json.loads((carpeta / "modulo_conectividad.json").read_text(encoding="utf-8"))
    entrada = carpeta / "modulo_pcb_entrada.json"
    pcb = carpeta / "modulo.kicad_pcb"
    reporte = carpeta / "modulo_pcb_colocacion.json"
    entrada.write_text(json.dumps({
        "plan": plan(conect), "conectividad": conect, "salida": str(pcb), "reporte": str(reporte),
        "huellas": str(base.kicad_app() / "Contents" / "SharedSupport" / "footprints"),
        "titulo": f"{p.PROYECTO} - Módulo LED {p.MODULO_MM[0]:.0f}x{p.MODULO_MM[1]:.0f} rev. {p.REVISION}",
        "nota": "Colocación generada por código; ruteo pendiente. LED en la cara F, resto en B.",
    }, ensure_ascii=False), encoding="utf-8")
    subprocess.run([str(base.kicad_python()), str(AQUI / "kicad_modulo.py"), str(entrada)], check=True,
                   capture_output=True, text=True)
    piezas = json.loads(reporte.read_text(encoding="utf-8"))
    (carpeta / "modulo.kicad_pro").write_text(json.dumps({"meta": {"filename": "modulo.kicad_pro", "version": 3}}),
                                              encoding="utf-8")
    return {"pcb": pcb, "solapes": solapes(piezas["piezas"]), "fuera": fuera_del_borde(piezas["piezas"]),
            "sin_colocar": piezas["sin_colocar"], "drc": drc(pcb), "piezas": len(piezas["piezas"])}
