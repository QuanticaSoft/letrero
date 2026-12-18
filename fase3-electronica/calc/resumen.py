"""Ejecuta todos los cálculos de la Fase 3."""
from calc import datos, led, potencia

MODULOS = {
    "LED y drivers": led,
    "Alimentación": potencia,
    "Datos y pines": datos,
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
            print(f"  [{'OK' if c.cumple else 'NO CUMPLE':9}] {c.nombre}: {c.valor:.4g} "
                  f"(límite {c.limite:.4g} {c.unidad}) {c.nota}")
    print(f"\nVerificaciones que no cumplen: {fallas}")
