"""Arma la PCB del módulo con la API pcbnew de KiCad 10. Se ejecuta con el Python que trae KiCad:

    <KiCad.app>/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 kicad_modulo.py entrada.json

entrada.json trae el plan (colocacion.py), la conectividad de SKiDL, la ruta de las huellas y la de salida.
Escribe el .kicad_pcb y un JSON con la posición final y el rectángulo de cada pieza del dorso.
No rutea: el ruteo se hace en KiCad (o con un autorruteador) sobre esta colocación.
"""
import json
import sys
from pathlib import Path

import pcbnew

ORIGEN = (150.0, 110.0)  # centro del módulo en la hoja de KiCad, mm
SEPARACION = 0.6
GIRO_90 = ("SSOP", "TSSOP", "R_0603", "C_0603", "C_0805", "C_1206", "C_1210", "Fuse_1812", "D_SMA")


def mm(x, y):
    """Coordenadas del módulo (Y hacia arriba) a la hoja de KiCad (Y hacia abajo)."""
    return pcbnew.VECTOR2I_MM(ORIGEN[0] + x, ORIGEN[1] - y)


def cargar(dir_huellas: Path, huella: str):
    lib, nombre = huella.split(":")
    fp = pcbnew.FootprintLoad(str(dir_huellas / f"{lib}.pretty"), nombre)
    if fp is None:
        raise RuntimeError(f"No existe la huella {huella}")
    return fp


def rectangulo(fp):
    capa = pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd
    caja = fp.GetCourtyard(capa).BBox()
    if caja.GetWidth() == 0:
        caja = fp.GetBoundingBox(False)
    return [pcbnew.ToMM(caja.GetLeft()) - ORIGEN[0], ORIGEN[1] - pcbnew.ToMM(caja.GetBottom()),
            pcbnew.ToMM(caja.GetRight()) - ORIGEN[0], ORIGEN[1] - pcbnew.ToMM(caja.GetTop())]


def main(ruta_entrada: str) -> None:
    e = json.loads(Path(ruta_entrada).read_text(encoding="utf-8"))
    dir_huellas = Path(e["huellas"])
    plan, conect = e["plan"], e["conectividad"]
    board = pcbnew.NewBoard(e["salida"])
    redes = {}
    for d in conect.values():
        for red in d["pads"].values():
            if red and red not in redes:
                redes[red] = pcbnew.NETINFO_ITEM(board, red)
                board.Add(redes[red])

    ancho, alto = plan["contorno"]
    borde = pcbnew.PCB_SHAPE(board)
    borde.SetShape(pcbnew.SHAPE_T_RECT)
    borde.SetStart(mm(-ancho / 2, alto / 2))
    borde.SetEnd(mm(ancho / 2, -alto / 2))
    borde.SetLayer(pcbnew.Edge_Cuts)
    borde.SetWidth(pcbnew.FromMM(0.1))
    board.Add(borde)

    def poner(ref, x, y, rot, lado):
        d = conect[ref]
        fp = cargar(dir_huellas, d["huella"])
        fp.SetReference(ref)
        fp.SetValue(d["valor"])
        fp.SetPosition(mm(x, y))
        fp.SetOrientationDegrees(rot)
        board.Add(fp)  # voltear una huella que todavía no está en la placa revienta pcbnew
        if lado == "B":
            fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        fp.SetDNP(d["dnp"])
        for pad in fp.Pads():
            red = d["pads"].get(pad.GetNumber(), "")
            if red:
                pad.SetNet(redes[red])
        return fp

    salida = {"piezas": {}, "sin_colocar": plan["sueltos"]}
    for ref, f in plan["fijos"].items():
        fp = poner(ref, f["x"], f["y"], f["rot"], f["lado"])
        salida["piezas"][ref] = {"lado": f["lado"], "rect": rectangulo(fp)}
    for g in plan["grupos"]:
        x = g["x0"]
        for ref in g["refs"]:
            rot = 90 if any(k in conect[ref]["huella"] for k in GIRO_90) else 0
            fp = poner(ref, 0, g["y"], rot, "B")
            izq, _, der, _ = rectangulo(fp)
            dx = x - izq
            fp.Move(pcbnew.VECTOR2I_MM(dx, 0))
            r = rectangulo(fp)
            # Centra la pieza en la franja aunque su ancla no esté en el centro del patio
            dy = g["y"] - (r[1] + r[3]) / 2
            fp.Move(pcbnew.VECTOR2I_MM(0, -dy))
            salida["piezas"][ref] = {"lado": "B", "rect": rectangulo(fp), "franja": g["franja"]}
            x = salida["piezas"][ref]["rect"][2] + SEPARACION

    for i, (texto, y) in enumerate(((e["titulo"], -alto / 2 - 6), (e["nota"], -alto / 2 - 10))):
        t = pcbnew.PCB_TEXT(board)
        t.SetText(texto)
        t.SetPosition(mm(-ancho / 2, y))
        t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
        t.SetLayer(pcbnew.Cmts_User)
        board.Add(t)
    pcbnew.SaveBoard(e["salida"], board)
    Path(e["reporte"]).write_text(json.dumps(salida, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
