"""Vista previa de la pantalla (LED ámbar sobre fondo negro) y exportación para el firmware."""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402

import params as p  # noqa: E402
from matriz import pictogramas as pg  # noqa: E402
from matriz.fuentes import GLIFOS, dibujar_caracter  # noqa: E402
from matriz.lienzo import Lienzo  # noqa: E402
from matriz.mensajes import CATALOGO, FUENTES, componer  # noqa: E402

AMBAR = "#ffb000"
APAGADO = "#262626"
MARCO = "#f2c200"


def _dibujar(ax, lienzo: Lienzo, titulo: str = ""):
    xs_on, ys_on, xs_off, ys_off = [], [], [], []
    for j, fila in enumerate(lienzo.px):
        for i, v in enumerate(fila):
            (xs_on if v else xs_off).append(i)
            (ys_on if v else ys_off).append(-j)
    ax.set_facecolor("black")
    ax.scatter(xs_off, ys_off, s=2.2, c=APAGADO, marker="o", linewidths=0)
    ax.scatter(xs_on, ys_on, s=6.5, c=AMBAR, marker="o", linewidths=0)
    ax.set_xlim(-3, lienzo.columnas + 2)
    ax.set_ylim(-lienzo.filas - 2, 3)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for borde in ax.spines.values():
        borde.set_color(MARCO)
        borde.set_linewidth(3)
    if titulo:
        ax.set_title(titulo, fontsize=9)


def catalogo(carpeta: Path) -> tuple[Path, Path]:
    carpeta.mkdir(parents=True, exist_ok=True)
    fig, ejes = plt.subplots(4, 3, figsize=(16.5, 13.5))
    with PdfPages(carpeta / "catalogo_mensajes.pdf") as pdf:
        for m, ax in zip(CATALOGO, ejes.flat):
            lienzo = componer(m)
            pct = lienzo.encendidos() / p.PIXELES * 100
            _dibujar(ax, lienzo, f"{m.nombre}  ({pct:.0f} % encendido)")
            individual, ax1 = plt.subplots(figsize=(11, 6.8))
            _dibujar(ax1, lienzo, f"{m.nombre} — {p.MATRIZ[0]}x{p.MATRIZ[1]} px, P{p.PASO:g}, "
                                  f"{p.AREA_ACTIVA[0]:.0f}x{p.AREA_ACTIVA[1]:.0f} mm")
            pdf.savefig(individual)
            plt.close(individual)
        fig.suptitle(f"Catálogo de mensajes — matriz {p.MATRIZ[0]}x{p.MATRIZ[1]} ámbar P{p.PASO:g}", fontsize=13)
        fig.tight_layout()
        png = carpeta / "catalogo_mensajes.png"
        fig.savefig(png, dpi=110)
    plt.close(fig)
    return png, carpeta / "catalogo_mensajes.pdf"


def exportar_json(carpeta: Path) -> list[Path]:
    """Mapas de bits por filas ('#' encendido, '.' apagado) para el firmware de la Fase 5."""
    carpeta.mkdir(parents=True, exist_ok=True)
    fuentes = {}
    for nombre, f in FUENTES.items():
        glifos = {}
        for c in GLIFOS:
            lienzo = Lienzo(f["columnas"], f["filas"])
            dibujar_caracter(lienzo, c, 0, 0, f)
            glifos[c] = lienzo.como_texto()
        fuentes[nombre] = {"parametros": f, "glifos": glifos}
    pictos = {}
    for nombre, funcion in pg.CATALOGO.items():
        lado = p.MATRIZ[1]
        lienzo = Lienzo(lado, lado)
        funcion(pg.Region(lienzo, 0, 0, lado, lado))
        pictos[nombre] = {"lado_px": lado, "bitmap": lienzo.como_texto()}
    rutas = []
    for archivo, datos in (("fuentes.json", fuentes), ("pictogramas.json", pictos)):
        ruta = carpeta / archivo
        ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")
        rutas.append(ruta)
    return rutas
