"""Ejecuta todos los cálculos y devuelve resultados + verificaciones.

Con --pantalla-kg se recalcula con otro peso de pantalla y con --json se
imprimen las verificaciones como JSON. La Fase 2 lo usa para comprobar que
la chata sigue cumpliendo con el peso real del gabinete.
"""
import argparse
import json

import params as p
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


def _argumentos():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pantalla-kg", type=float, help="peso de la pantalla a usar en lugar de params.PANTALLA_KG")
    ap.add_argument("--json", action="store_true")
    return ap.parse_args()


if __name__ == "__main__":
    args = _argumentos()
    if args.pantalla_kg is not None:
        p.PANTALLA_KG = args.pantalla_kg
    if args.json:
        print(json.dumps([{"grupo": t, "nombre": c.nombre, "valor": c.valor, "limite": c.limite, "unidad": c.unidad,
                           "cumple": c.cumple, "nota": c.nota} for t, (_, cs) in ejecutar().items() for c in cs],
                         ensure_ascii=False))
        raise SystemExit(0)
    fallas = 0
    for titulo, (_, checks) in ejecutar().items():
        print(f"\n== {titulo}")
        for c in checks:
            fallas += not c.cumple
            marca = "OK" if c.cumple else "NO CUMPLE"
            print(f"  [{marca:9}] {c.nombre}: {c.valor:.2f} (límite {c.limite:.2f} {c.unidad}) {c.nota}")
    print(f"\nVerificaciones que no cumplen: {fallas}")
