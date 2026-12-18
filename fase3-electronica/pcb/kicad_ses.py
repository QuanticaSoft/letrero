"""Importa el SES de Freerouting en la PCB y agrega los rellenos de cobre. Corre con el Python de KiCad:

    python3 kicad_ses.py placa.kicad_pcb ruteo.ses "{'rellenos': [(red, capa), ...], 'margen': 0.5, 'contorno': (320, 160)}"

Los rellenos se agregan después del ruteo para no estorbar al autorruteador; kicad-cli los llena en el DRC.
"""
import ast
import sys

import pcbnew

from kicad_placa import zona


def main(pcb: str, ses: str, opciones: str) -> None:
    o = ast.literal_eval(opciones)
    board = pcbnew.LoadBoard(pcb)
    if not pcbnew.ImportSpecctraSES(board, ses):
        raise RuntimeError("No se pudo importar el SES")
    ancho, alto = o["contorno"]
    m = o["margen"]
    for red, capa in o["rellenos"]:
        zona(board, board.FindNet(red), getattr(pcbnew, capa), (-ancho / 2 + m, -alto / 2 + m, ancho / 2 - m, alto / 2 - m))
    pcbnew.SaveBoard(pcb, board)


if __name__ == "__main__":
    main(*sys.argv[1:4])
