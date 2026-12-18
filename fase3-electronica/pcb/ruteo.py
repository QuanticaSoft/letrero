"""Autorruteo con Freerouting: clases de red en el DSN, ruteo sin interfaz e importación del SES en KiCad.

Freerouting tarda de 15 a 60 min por placa, así que no corre en cada build: el SES se guarda junto a la PCB
con la firma (SHA-256) del DSN que lo produjo. Mientras la colocación y las redes no cambien, el DSN da la
misma firma y el build reimporta el SES guardado; si cambian, la PCB queda sin rutear hasta `--rutear`.
"""
import hashlib
import os
import re
import subprocess
from collections import defaultdict
from pathlib import Path

from circuitos import base

AQUI = Path(__file__).resolve().parent
FREEROUTING = Path(os.environ.get("FREEROUTING", AQUI.parents[1] / "herramientas" / "freerouting" / "freerouting-cli"))


def clases_dsn(texto: str, anchos_mm: dict[str, float], separacion_mm: float) -> str:
    """Saca de kicad_default las redes con ancho propio y crea una clase por cada ancho (unidades: µm)."""
    m = re.search(r"\(class kicad_default (.*?)\n\s*\(circuit\s*\(use_via (\"[^\"]+\")\s*\)\s*\)\s*\(rule.*?\)\s*\)\s*\)",
                  texto, re.S)
    if not m:
        raise ValueError("El DSN no tiene la clase kicad_default con el formato esperado")
    redes = m.group(1).split()
    via = m.group(2)
    por_ancho = defaultdict(list)
    for red in redes:
        if red in anchos_mm:
            por_ancho[anchos_mm[red]].append(red)
    resto = [r for r in redes if r not in anchos_mm]
    sep = round(separacion_mm * 1000)

    def clase(nombre, nets, ancho_mm):
        return (f"(class {nombre} {' '.join(nets)}\n      (circuit (use_via {via}))\n"
                f"      (rule (width {round(ancho_mm * 1000)}) (clearance {sep})))")

    bloques = [clase("kicad_default", resto, 0.25)]
    bloques += [clase(f"ancho_{round(a * 1000)}", nets, a) for a, nets in sorted(por_ancho.items())]
    return texto[:m.start()] + "\n    ".join(bloques) + texto[m.end():]


def rutear_dsn(dsn: Path, ses: Path, pasadas: int, tiempo_max_s: int = 4 * 3600) -> str:
    if not FREEROUTING.exists():
        raise FileNotFoundError(f"Falta Freerouting en {FREEROUTING}. Ver README (Fase 3) o definir FREEROUTING.")
    ses.unlink(missing_ok=True)
    r = subprocess.run([str(FREEROUTING), "-de", str(dsn), "-do", str(ses), "-mp", str(pasadas)],
                       capture_output=True, text=True, timeout=tiempo_max_s)
    if not ses.exists():
        raise RuntimeError(f"Freerouting no generó el SES:\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")
    return r.stdout


def firma(dsn: Path) -> str:
    return hashlib.sha256(dsn.read_bytes()).hexdigest()


def aplicar(pcb: Path, dsn: Path, rutear: bool, rellenos: list[tuple[str, str]], contorno: tuple) -> str:
    """Devuelve el estado: "ruteada", "sin rutear" o "ruteo desactualizado"."""
    import params as p

    ses, archivo_firma = pcb.with_suffix(".ses"), pcb.with_suffix(".ses.sha256")
    if rutear:
        pcb.with_suffix(".freerouting.log").write_text(rutear_dsn(dsn, ses, p.FREEROUTING_PASADAS), encoding="utf-8")
        archivo_firma.write_text(firma(dsn) + "\n", encoding="utf-8")
    if not ses.exists():
        return "sin rutear"
    if not archivo_firma.exists() or archivo_firma.read_text(encoding="utf-8").strip() != firma(dsn):
        return "ruteo desactualizado"
    importar(pcb, ses, rellenos, p.PCB_REGLAS["margen_plano"], contorno)
    return "ruteada"


def importar(pcb: Path, ses: Path, rellenos: list[tuple[str, str]], margen_mm: float, contorno: tuple) -> None:
    subprocess.run([str(base.kicad_python()), str(AQUI / "kicad_ses.py"), str(pcb), str(ses),
                    repr({"rellenos": rellenos, "margen": margen_mm, "contorno": contorno})],
                   check=True, capture_output=True, text=True)
