"""Datos de la Fase 2 que salen de su código (catálogo de mensajes), leídos en un subproceso.

Las dos fases tienen paquetes `calc` y `params` con el mismo nombre, por eso no se importan juntas.
"""
import json
import subprocess
import sys
from functools import cache
from pathlib import Path

CARPETA_F2 = Path(__file__).resolve().parents[2] / "fase2-pantalla"
_CODIGO = ("import json; from calc.optica_consumo import fraccion_encendida; "
           "m, x = fraccion_encendida(); print(json.dumps({'media': m, 'maxima': x}))")


@cache
def fraccion_encendida() -> dict:
    salida = subprocess.run([sys.executable, "-c", _CODIGO], cwd=CARPETA_F2, check=True,
                            capture_output=True, text=True).stdout
    return json.loads(salida)
