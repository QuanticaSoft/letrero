import sys
from pathlib import Path

# El paquete `comun` está en la raíz del repositorio, compartido por todas las fases
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from comun.verificacion import Verificacion, mayor_o_igual, menor_o_igual  # noqa: E402,F401
