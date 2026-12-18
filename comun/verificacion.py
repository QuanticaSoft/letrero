from dataclasses import dataclass


@dataclass(frozen=True)
class Verificacion:
    nombre: str
    valor: float
    limite: float
    unidad: str
    cumple: bool
    nota: str = ""


def menor_o_igual(nombre, valor, limite, unidad, nota=""):
    return Verificacion(nombre, valor, limite, unidad, valor <= limite, nota)


def mayor_o_igual(nombre, valor, limite, unidad, nota=""):
    return Verificacion(nombre, valor, limite, unidad, valor >= limite, nota)
