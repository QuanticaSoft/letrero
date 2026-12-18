"""Arma una PCB (módulo o controlador) con la API pcbnew de KiCad 10. Se ejecuta con el Python que trae KiCad:

    <KiCad.app>/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 kicad_placa.py entrada.json

entrada.json trae el plan de colocación, la conectividad de SKiDL, la ruta de las huellas y la de salida.
Coordenadas del plan en mm, origen al centro de la placa e Y hacia arriba.
Escribe el .kicad_pcb y un JSON con la posición final y el rectángulo de cada pieza.
Deja la placa lista para el autorruteador: capas, reglas, planos internos y zonas fijas (bus de 24 V).
Después exporta el DSN para Freerouting.
"""
import json
import sys
from pathlib import Path

import pcbnew

ORIGEN = (150.0, 110.0)  # centro de la placa en la hoja de KiCad, mm
SEPARACION = 0.6
GIRO_90 = ("SSOP", "TSSOP", "R_0603", "C_0603", "C_0805", "C_1206", "C_1210", "Fuse_1812", "D_SMA")


def mm(x, y):
    """Coordenadas de la placa (Y hacia arriba) a la hoja de KiCad (Y hacia abajo)."""
    return pcbnew.VECTOR2I_MM(ORIGEN[0] + x, ORIGEN[1] - y)


def cargar(dirs: dict, huella: str):
    lib, nombre = huella.split(":")
    carpeta = dirs["propias"] if lib == "letrero" else dirs["kicad"] / f"{lib}.pretty"
    fp = pcbnew.FootprintLoad(str(carpeta), nombre)
    if fp is None:
        raise RuntimeError(f"No existe la huella {huella}")
    return fp


def ajustar_separacion(fp, board):
    """Huellas de paso fino (LGA de 0.5 mm) con pads más juntos que la regla general: se les baja la
    separación local hasta su propia distancia entre pads, hasta 0.1 mm (`separacion_min`, mínimo de JLCPCB)."""
    regla = board.GetDesignSettings().m_NetSettings.GetDefaultNetclass().GetClearance()
    pads = list(fp.Pads())
    minima = regla
    for i, a in enumerate(pads):
        for b in pads[i + 1:]:
            if a.GetNumber() != b.GetNumber() and a.IsOnCopperLayer() and b.IsOnCopperLayer():
                forma = a.GetEffectiveShape(pcbnew.F_Cu if a.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu)
                otra = b.GetEffectiveShape(pcbnew.F_Cu if b.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu)
                d = forma.GetClearance(otra)
                if 0 < d < minima:
                    minima = d
    if minima < regla:
        fp.SetLocalClearance(max(pcbnew.FromMM(0.1), minima - pcbnew.FromMM(0.005)))


def rectangulo(fp):
    capa = pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd
    caja = fp.GetCourtyard(capa).BBox()
    if caja.GetWidth() == 0:
        caja = fp.GetBoundingBox(False)
    return [pcbnew.ToMM(caja.GetLeft()) - ORIGEN[0], ORIGEN[1] - pcbnew.ToMM(caja.GetBottom()),
            pcbnew.ToMM(caja.GetRight()) - ORIGEN[0], ORIGEN[1] - pcbnew.ToMM(caja.GetTop())]


def zona(board, red, capa, rect, prioridad=0, solida=False):
    """Zona rectangular; rect = (x0, y0, x1, y1) en coordenadas de la placa."""
    z = pcbnew.ZONE(board)
    z.SetLayer(capa)
    z.SetNet(red)
    z.SetAssignedPriority(prioridad)
    z.SetLocalClearance(pcbnew.FromMM(0.3))
    z.SetMinThickness(pcbnew.FromMM(0.25))
    z.SetThermalReliefGap(pcbnew.FromMM(0.3))
    z.SetThermalReliefSpokeWidth(pcbnew.FromMM(0.5))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if solida else pcbnew.ZONE_CONNECTION_THERMAL)
    contorno = z.Outline()
    contorno.NewOutline()
    x0, y0, x1, y1 = rect
    for x, y in ((x0, y1), (x1, y1), (x1, y0), (x0, y0)):
        contorno.Append(mm(x, y))
    board.Add(z)
    return z


def preparar_capas(board, e, redes):
    r = e["reglas"]
    board.SetCopperLayerCount(e["capas"])
    if e["capas"] == 4:
        # Las capas de plano no las usa el autorruteador para señales
        board.SetLayerType(pcbnew.In1_Cu, pcbnew.LT_POWER)
        board.SetLayerType(pcbnew.In2_Cu, pcbnew.LT_POWER)
    ajustes = board.GetDesignSettings()
    # Las vías térmicas del ESP32-S3-WROOM-1 son de 0.2 mm; JLCPCB fabrica hasta 0.15 mm en 4 capas
    ajustes.m_MinThroughDrill = pcbnew.FromMM(r.get("taladro_min", 0.3))
    clase = ajustes.m_NetSettings.GetDefaultNetclass()
    clase.SetClearance(pcbnew.FromMM(r["separacion"]))
    clase.SetTrackWidth(pcbnew.FromMM(r["pista"]))
    clase.SetViaDiameter(pcbnew.FromMM(r["via"][0]))
    clase.SetViaDrill(pcbnew.FromMM(r["via"][1]))
    ancho, alto = e["plan"]["contorno"]
    m = r["margen_plano"]
    for red, capa in e["planos"].items():
        zona(board, redes[red], getattr(pcbnew, capa), (-ancho / 2 + m, -alto / 2 + m, ancho / 2 - m, alto / 2 - m))
    for z in e["zonas_fijas"]:
        zona(board, redes[z["red"]], getattr(pcbnew, z["capa"]), z["rect"], prioridad=10, solida=True)


def main(ruta_entrada: str) -> None:
    e = json.loads(Path(ruta_entrada).read_text(encoding="utf-8"))
    dir_huellas = {"kicad": Path(e["huellas"]), "propias": Path(e.get("huellas_propias", ""))}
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
        ajustar_separacion(fp, board)
        for pad in fp.Pads():
            red = d["pads"].get(pad.GetNumber(), "")
            if red:
                pad.SetNet(redes[red])
        return fp

    salida = {"piezas": {}, "sin_colocar": plan["sueltos"]}
    for ref, f in plan["fijos"].items():
        fp = poner(ref, f["x"], f["y"], f["rot"], f["lado"])
        salida["piezas"][ref] = {"lado": f["lado"], "rect": rectangulo(fp)}
    x = 0.0
    for g in plan["grupos"]:
        x = x if g["x0"] is None else g["x0"]  # sin x0 la fila sigue donde terminó la anterior
        for ref in g["refs"]:
            rot = 90 if any(k in conect[ref]["huella"] for k in GIRO_90) else 0
            lado = g.get("lado", "B")
            fp = poner(ref, 0, g["y"], rot, lado)
            izq, _, der, _ = rectangulo(fp)
            dx = x - izq
            fp.Move(pcbnew.VECTOR2I_MM(dx, 0))
            r = rectangulo(fp)
            # Centra la pieza en la franja aunque su ancla no esté en el centro del patio
            dy = g["y"] - (r[1] + r[3]) / 2
            fp.Move(pcbnew.VECTOR2I_MM(0, -dy))
            salida["piezas"][ref] = {"lado": lado, "rect": rectangulo(fp), "franja": g.get("franja")}
            x = salida["piezas"][ref]["rect"][2] + SEPARACION

    preparar_capas(board, e, redes)

    for i, (texto, y) in enumerate(((e["titulo"], -alto / 2 - 6), (e["nota"], -alto / 2 - 10))):
        t = pcbnew.PCB_TEXT(board)
        t.SetText(texto)
        t.SetPosition(mm(-ancho / 2, y))
        t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
        t.SetLayer(pcbnew.Cmts_User)
        board.Add(t)
    pcbnew.SaveBoard(e["salida"], board)
    Path(e["reporte"]).write_text(json.dumps(salida, indent=1), encoding="utf-8")
    if e.get("dsn"):
        if not pcbnew.ExportSpecctraDSN(board, e["dsn"]):
            raise RuntimeError("No se pudo exportar el DSN")


if __name__ == "__main__":
    main(sys.argv[1])
