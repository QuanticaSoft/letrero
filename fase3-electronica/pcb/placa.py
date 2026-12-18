"""Pasos comunes a todas las PCB: armado con el Python de KiCad, ruteo (ver ruteo.aplicar) y DRC."""
import json
import subprocess
from collections import Counter
from pathlib import Path

import params as p
from circuitos import base
from pcb import ruteo

AQUI = Path(__file__).resolve().parent


def solapes(piezas: dict, excluidas: tuple = ()) -> list[tuple[str, str]]:
    """Choques entre rectángulos de patio. Las excluidas (patio con zona de antena) quedan al DRC de KiCad."""
    lista = [(r, d) for r, d in piezas.items() if r not in excluidas]
    malos = []
    for i, (ra, da) in enumerate(lista):
        for rb, db in lista[i + 1:]:
            a, b = da["rect"], db["rect"]
            if da["lado"] == db["lado"] and a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                malos.append((ra, rb))
    return malos


def fuera_del_borde(piezas: dict, contorno: tuple, permitidas: tuple = ()) -> list[str]:
    ancho, alto = contorno
    return [r for r, d in piezas.items() if r not in permitidas and
            (d["rect"][0] < -ancho / 2 or d["rect"][2] > ancho / 2 or d["rect"][1] < -alto / 2 or d["rect"][3] > alto / 2)]


def drc(pcb: Path) -> dict:
    reporte = pcb.with_suffix(".drc.json")
    # --refill-zones: el relleno desde el Python de KiCad sin interfaz no respeta los agujeros NPTH
    subprocess.run([str(base.kicad_cli()), "pcb", "drc", "--refill-zones", "--save-board", "--format", "json",
                    "--severity-error", "-o", str(reporte), str(pcb)], check=True, capture_output=True)
    datos = json.loads(reporte.read_text(encoding="utf-8"))
    tipos = Counter(v["type"] for v in datos.get("violations", []))
    return {"violaciones": dict(tipos), "sin_rutear": len(datos.get("unconnected_items", []))}


def proyecto(nombre: str) -> dict:
    """Reglas de diseño en el .kicad_pro: kicad-cli las lee de ahí al correr el DRC, no del .kicad_pcb."""
    r = p.PCB_REGLAS
    return {
        "meta": {"filename": f"{nombre}.kicad_pro", "version": 3},
        "board": {"design_settings": {"rules": {
            "min_clearance": r["separacion_min"], "min_track_width": r["pista_min"],
            "min_through_hole_diameter": r["taladro_min"], "min_via_diameter": 0.45, "min_hole_clearance": 0.25},
            # Los rellenos se agregan después del ruteo, con todo ya conectado por pistas o planos (0 sin rutear):
            # un pad con un solo rayo térmico no queda aislado, solo con menos cobre
            "rule_severities": {"starved_thermal": "warning"}}},
        "net_settings": {"classes": [{"name": "Default", "clearance": r["separacion"], "track_width": r["pista"],
                                      "via_diameter": r["via"][0], "via_drill": r["via"][1]}]},
    }


def generar(nombre: str, plan: dict, titulo: str, nota: str, anchos: dict, rellenos: list, rutear: bool = False,
            zonas_fijas: tuple = (), planos: dict | None = None, permitidas_fuera: tuple = (),
            capas: int = p.PCB_CAPAS) -> dict:
    carpeta = base.SALIDA_KICAD / nombre
    pcb = carpeta / f"{nombre}.kicad_pcb"
    if nombre in p.PCB_CONGELADAS:
        # Ya se revisó a mano en KiCad: regenerarla borraría ese trabajo, solo se verifica
        return {"pcb": pcb, "solapes": [], "fuera": [], "sin_colocar": [], "drc": drc(pcb), "piezas": None,
                "ruteo": "congelada (editada a mano)"}
    conect = json.loads((carpeta / f"{nombre}_conectividad.json").read_text(encoding="utf-8"))
    entrada = carpeta / f"{nombre}_pcb_entrada.json"
    reporte = carpeta / f"{nombre}_pcb_colocacion.json"
    entrada.write_text(json.dumps({
        "plan": plan, "conectividad": conect, "salida": str(pcb), "reporte": str(reporte),
        "huellas": str(base.kicad_app() / "Contents" / "SharedSupport" / "footprints"),
        "huellas_propias": str(base.SALIDA_KICAD / "letrero.pretty"),
        "titulo": titulo, "nota": nota, "capas": capas, "reglas": p.PCB_REGLAS,
        "planos": p.PCB_PLANOS if planos is None else planos, "zonas_fijas": list(zonas_fijas), "dsn": str(pcb.with_suffix(".dsn")),
    }, ensure_ascii=False), encoding="utf-8")
    r = subprocess.run([str(base.kicad_python()), str(AQUI / "kicad_placa.py"), str(entrada)],
                       capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"kicad_placa.py falló:\n{r.stderr[-3000:]}")
    piezas = json.loads(reporte.read_text(encoding="utf-8"))
    dsn = pcb.with_suffix(".dsn")
    dsn.write_text(ruteo.clases_dsn(dsn.read_text(encoding="utf-8"), anchos, p.PCB_REGLAS["separacion"]),
                   encoding="utf-8")
    ruteado = ruteo.aplicar(pcb, dsn, rutear, rellenos, plan["contorno"])
    (carpeta / f"{nombre}.kicad_pro").write_text(json.dumps(proyecto(nombre), indent=1), encoding="utf-8")
    return {"pcb": pcb, "solapes": solapes(piezas["piezas"], permitidas_fuera),
            "fuera": fuera_del_borde(piezas["piezas"], plan["contorno"], permitidas_fuera),
            "sin_colocar": piezas["sin_colocar"], "drc": drc(pcb), "piezas": len(piezas["piezas"]),
            "ruteo": ruteado}
