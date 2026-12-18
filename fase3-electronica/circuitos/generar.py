"""Construye cada tarjeta con SKiDL y escribe netlist, esquemático, BOM y conectividad para la PCB.

SKiDL guarda las piezas en un circuito global: cada tarjeta se construye después de `reset()`.
"""
import builtins
import csv
import json
import logging
import re
import subprocess
from collections import defaultdict
from pathlib import Path

from circuitos import base, huellas, simbolos

PLACAS = {
    "modulo": "Módulo LED 320 x 160 (16 x 8 px)",
    "controlador": "Tarjeta controladora",
    "sensor_luz": "Sensor de luz OPT3001",
}


def _preparar():
    base.configurar_entorno()
    simbolos.escribir(base.LIB_PROPIA)
    huellas.escribir(base.SALIDA_KICAD / "letrero.pretty")
    import skidl

    skidl.set_default_tool(skidl.KICAD)
    logging.getLogger("skidl").setLevel(logging.ERROR)
    return skidl


def _construir(skidl, placa: str, variante: str):
    skidl.reset()
    from circuitos import controlador, modulo, sensor_luz

    if placa == "modulo":
        modulo.circuito(variante)
    elif placa == "controlador":
        controlador.circuito()
    else:
        sensor_luz.circuito()
    circuito = builtins.default_circuit
    for parte in circuito.parts:
        parte.tag = parte.ref  # referencias estables entre corridas (sin etiquetas aleatorias)
    return circuito


def conectividad(circuito) -> dict:
    partes = {}
    for parte in circuito.parts:
        if parte.ref.startswith("#"):
            continue
        partes[parte.ref] = {
            "huella": parte.footprint, "valor": str(parte.value), "dnp": bool(getattr(parte, "dnp", False)),
            "grupo": parte.fields.get("Grupo PCB", ""),
            "pads": {str(pin.num): (pin.net.name if pin.net and pin.net is not circuito.NC else "")
                     for pin in parte.pins},
        }
    return partes


def _grupos(pares) -> set[frozenset]:
    redes = defaultdict(set)
    for red, nodo in pares:
        redes[red].add(nodo)
    return {frozenset(n) for n in redes.values() if len(n) > 1}


def comparar_esquematico(sch: Path, datos: dict) -> list[str]:
    """Exporta con kicad-cli la netlist del esquemático y la compara, red por red, con la de SKiDL."""
    salida = sch.with_suffix(".kicad.net")
    subprocess.run([str(base.kicad_cli()), "sch", "export", "netlist", "-o", str(salida), str(sch)],
                   check=True, capture_output=True)
    texto = salida.read_text(encoding="utf-8")
    pares = []
    for bloque in texto.split("(net\n")[1:]:
        nombre = re.search(r'\(name "([^"]*)"', bloque).group(1)
        pares += [(nombre, (ref, pad)) for ref, pad in re.findall(r'\(ref "([^"]+)"\)\s*\(pin "([^"]+)"', bloque)]
    kicad = _grupos(pares)
    skidl = _grupos((red, (ref, pad)) for ref, d in datos.items() for pad, red in d["pads"].items() if red)
    faltan = [", ".join(sorted(f"{r}.{p}" for r, p in g)) for g in skidl - kicad]
    sobran = [", ".join(sorted(f"{r}.{p}" for r, p in g)) for g in kicad - skidl]
    return [f"falta: {g}" for g in faltan] + [f"sobra: {g}" for g in sobran]


def bom(circuito, ruta: Path) -> list[dict]:
    """BOM en formato de JLCPCB (Comment, Designator, Footprint, LCSC) más columnas de control."""
    grupos = defaultdict(list)
    for parte in circuito.parts:
        if getattr(parte, "dnp", False) or parte.name == "MountingHole" or parte.ref.startswith("#"):
            continue
        f = parte.fields
        clave = (str(parte.value), parte.footprint.split(":")[-1], f.get("LCSC", ""), f.get("MPN", ""),
                 f.get("Estado LCSC", ""), f.get("Nota", ""))
        grupos[clave].append(parte.ref)
    filas = []
    for (valor, huella, lcsc, mpn, estado, nota), refs in sorted(grupos.items(), key=lambda x: x[1][0]):
        filas.append({"Comment": valor, "Designator": ",".join(sorted(refs)), "Footprint": huella,
                      "LCSC": lcsc, "Cantidad": len(refs), "MPN": mpn, "Estado LCSC": estado, "Nota": nota,
                      "Montaje": "a mano (THT)" if huella.startswith(("LED_Oval", "TerminalBlock", "IDC",
                                                                          "PinHeader")) else "SMT JLCPCB"})
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    return filas


def generar(placa: str, variantes: list[str], esquematico: bool = True) -> dict:
    skidl = _preparar()
    carpeta = base.SALIDA_KICAD / placa
    carpeta.mkdir(parents=True, exist_ok=True)
    huellas.tablas_de_librerias(carpeta)
    resultado = {"placa": placa, "boms": {}}
    for i, variante in enumerate(variantes):
        circuito = _construir(skidl, placa, variante)
        sufijo = f"_{variante.replace(' ', '')}" if len(variantes) > 1 else ""
        resultado["boms"][variante] = bom(circuito, base.SALIDA_KICAD.parent / "bom" / f"BOM_{placa}{sufijo}.csv")
        if i:
            continue
        # La netlist y el esquemático son los mismos en todas las variantes (solo cambian los DNP)
        circuito.generate_netlist(file_=str(carpeta / f"{placa}.net"))
        datos = conectividad(circuito)
        (carpeta / f"{placa}_conectividad.json").write_text(json.dumps(datos, indent=1, ensure_ascii=False),
                                                            encoding="utf-8")
        resultado["piezas"] = len(datos)
        resultado["redes"] = len(circuito.get_nets())
        if esquematico:
            try:
                circuito.generate_schematic(filepath=str(carpeta), top_name=placa, title=PLACAS[placa],
                                            flatness=0, mode="labels", label_local_nets=True)
                resultado["esquematico"] = str(carpeta / f"{placa}.kicad_sch")
                resultado["diferencias_esquematico"] = comparar_esquematico(carpeta / f"{placa}.kicad_sch", datos)
            except Exception as e:  # el ubicador automático puede fallar en placas muy grandes
                resultado["esquematico_error"] = f"{type(e).__name__}: {e}"
    return resultado


def erc(sch: Path) -> dict[str, int]:
    """ERC de kicad-cli: cuenta las violaciones por tipo (solo errores)."""
    salida = sch.with_suffix(".erc.json")
    subprocess.run([str(base.kicad_cli()), "sch", "erc", "--format", "json", "--severity-error",
                    "-o", str(salida), str(sch)], check=True, capture_output=True)
    datos = json.loads(salida.read_text())
    tipos = defaultdict(int)
    for hoja in datos.get("sheets", []):
        for v in hoja.get("violations", []):
            tipos[v["type"]] += 1
    salida.unlink()
    return dict(tipos)
