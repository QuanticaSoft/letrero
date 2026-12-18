"""Ejecuta todos los cálculos y devuelve resultados + verificaciones."""
from calc import chasis, mastil, pesos_cg, viento_volcamiento

MODULOS = {
    "Pesos y centro de gravedad": pesos_cg,
    "Viento y vuelco": viento_volcamiento,
    "Mástil": mastil,
    "Chasis y estabilizadores": chasis,
}


def ejecutar() -> dict[str, tuple[dict, list]]:
    salida = {}
    for titulo, modulo in MODULOS.items():
        r = modulo.calcular()
        salida[titulo] = (r, modulo.verificar(r))
    return salida


if __name__ == "__main__":
    fallas = 0
    for titulo, (_, checks) in ejecutar().items():
        print(f"\n== {titulo}")
        for c in checks:
            fallas += not c.cumple
            marca = "OK" if c.cumple else "NO CUMPLE"
            print(f"  [{marca:9}] {c.nombre}: {c.valor:.2f} (límite {c.limite:.2f} {c.unidad}) {c.nota}")
    print(f"\nVerificaciones que no cumplen: {fallas}")
