"""Ejecuta todos los cálculos de la Fase 2."""
from calc import acople_fase1, gabinete, legibilidad, optica_consumo

MODULOS = {
    "Legibilidad": legibilidad,
    "Brillo y consumo": optica_consumo,
    "Gabinete": gabinete,
    "Acople con la chata (Fase 1)": acople_fase1,
}


def ejecutar() -> dict[str, tuple[dict, list]]:
    salida = {}
    for titulo, modulo in MODULOS.items():
        r = modulo.calcular()
        salida[titulo] = (r, modulo.verificar(r))
    return salida


if __name__ == "__main__":
    fallas = 0
    for titulo, (r, checks) in ejecutar().items():
        print(f"\n== {titulo}")
        for c in checks:
            fallas += not c.cumple
            print(f"  [{'OK' if c.cumple else 'NO CUMPLE':9}] {c.nombre}: {c.valor:.2f} "
                  f"(límite {c.limite:.2f} {c.unidad}) {c.nota}")
    print(f"\nVerificaciones que no cumplen: {fallas}")
