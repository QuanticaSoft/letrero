"""Lista de materiales (BOM): piezas fabricadas, metros de tubo por perfil y compras."""
import csv
from collections import defaultdict
from pathlib import Path

import params as p

LARGO_BARRA = 6000  # mm, largo comercial de los tubos en Bolivia
DESPERDICIO_CORTE = 1.10
RETAZO_MAX_M = 1.5


def filas_piezas() -> list[dict]:
    filas = []
    for tipo, lista in (("Fabricada", p.piezas_estructurales()), ("Comprada", p.componentes_comprados())):
        for pz in lista:
            filas.append({
                "tipo": tipo,
                "codigo": pz.codigo,
                "descripcion": pz.descripcion,
                "perfil": pz.perfil.nombre if pz.perfil else "",
                "largo_mm": round(pz.largo) if pz.largo else "",
                "cantidad": pz.cantidad,
                "kg_total": round(pz.kg_total, 1),
                "lamina": pz.lamina,
            })
    return filas


def resumen_tubos() -> list[dict]:
    """Barras de 6 m por perfil, con un margen de desperdicio."""
    metros = defaultdict(float)
    kg_m = {}
    for pz in p.piezas_estructurales():
        if pz.perfil and pz.largo:
            metros[pz.perfil.nombre] += pz.largo * pz.cantidad / 1000
            kg_m[pz.perfil.nombre] = pz.perfil.kg_m
    resumen = []
    for nombre, m in sorted(metros.items()):
        if m < RETAZO_MAX_M:
            # Tubos SCH40 y planchuelas cortas: se compra un retazo, no una barra entera
            compra_m = round(m * DESPERDICIO_CORTE + 0.05, 1)
            resumen.append({"perfil": nombre, "metros_netos": round(m, 2), "compra": f"retazo de {compra_m} m",
                            "kg_compra": round(compra_m * kg_m[nombre], 1)})
            continue
        barras = int(-(-m * DESPERDICIO_CORTE * 1000 // LARGO_BARRA))
        resumen.append({"perfil": nombre, "metros_netos": round(m, 2), "compra": f"{barras} barra(s) de 6 m",
                        "kg_compra": round(barras * LARGO_BARRA / 1000 * kg_m[nombre], 1)})
    return resumen


def escribir(carpeta: Path) -> list[Path]:
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = []
    for nombre, filas in (("bom_piezas.csv", filas_piezas()), ("bom_compra_tubos.csv", resumen_tubos())):
        ruta = carpeta / nombre
        with ruta.open("w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=list(filas[0].keys()), delimiter=";")
            w.writeheader()
            w.writerows(filas)
        rutas.append(ruta)
    return rutas
