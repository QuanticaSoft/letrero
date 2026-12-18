"""Lámina A3 horizontal: geometría 1:1 en mm dentro del DXF, con marco y rótulo escalados.

En CAD el DXF se abre en mm reales y se puede medir directo. El PDF se imprime
en A3 a la escala de la lámina.
"""
from datetime import date
from math import cos, radians, sin
from pathlib import Path

import ezdxf
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from ezdxf.addons.drawing import Frontend, RenderContext  # noqa: E402
from ezdxf.addons.drawing.config import BackgroundPolicy, Configuration, LineweightPolicy  # noqa: E402
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend  # noqa: E402

A3 = (420.0, 297.0)
MM_POR_PULGADA = 25.4

CAPAS = {
    # nombre: (color ACI, tipo de línea, grosor en centésimas de mm)
    "CONTORNO": (7, "Continuous", 50),
    "DETALLE": (7, "Continuous", 25),
    "OCULTO": (8, "DASHED", 25),
    "EJES": (1, "CENTER", 18),
    "COTAS": (5, "Continuous", 18),
    "TEXTO": (7, "Continuous", 25),
    "MARCO": (7, "Continuous", 70),
    "CORTE_CNC": (1, "Continuous", 35),
    "PLIEGUE": (3, "DASHED", 25),
    "MOVIL": (30, "Continuous", 35),
}


class Lamina:
    def __init__(self, codigo: str, titulo: str, escala: float, proyecto: str, revision: str = "A"):
        self.proyecto = proyecto
        self.revision = revision
        self.codigo = codigo
        self.titulo = titulo
        self.escala = escala
        self.doc = ezdxf.new("R2010", setup=True)
        self.doc.units = ezdxf.units.MM
        self.msp = self.doc.modelspace()
        for nombre, (color, tipo, grosor) in CAPAS.items():
            self.doc.layers.add(nombre, color=color, linetype=tipo, lineweight=grosor)
        s = escala
        self.doc.header["$LTSCALE"] = s * 0.5
        self.doc.dimstyles.new("COTA", dxfattribs={
            "dimtxt": 2.2 * s, "dimasz": 2.0 * s, "dimexo": 1.0 * s, "dimexe": 1.5 * s,
            "dimgap": 0.8 * s, "dimdec": 0, "dimtad": 1, "dimtih": 0, "dimtoh": 0,
            "dimclrd": 5, "dimclre": 5, "dimclrt": 5, "dimtxsty": "OpenSans", "dimlunit": 2,
        })
        self.ancho, self.alto = A3[0] * s, A3[1] * s
        self._marco()

    # --- coordenadas de papel (mm sobre la hoja) --------------------------
    def papel(self, xp: float, yp: float) -> tuple[float, float]:
        return xp * self.escala, yp * self.escala

    # --- primitivas en mm reales ------------------------------------------
    def linea(self, p1, p2, capa="CONTORNO"):
        self.msp.add_line(p1, p2, dxfattribs={"layer": capa})

    def polilinea(self, puntos, cerrada=False, capa="CONTORNO"):
        self.msp.add_lwpolyline(puntos, close=cerrada, dxfattribs={"layer": capa})

    def rect(self, x, y, ancho, alto, capa="CONTORNO"):
        self.polilinea([(x, y), (x + ancho, y), (x + ancho, y + alto), (x, y + alto)], True, capa)

    def rect_centro(self, cx, cy, ancho, alto, capa="CONTORNO"):
        self.rect(cx - ancho / 2, cy - alto / 2, ancho, alto, capa)

    def rect_rotado(self, cx, cy, ancho, alto, angulo_grados, capa="CONTORNO"):
        a = radians(angulo_grados)
        esquinas = [(-ancho / 2, -alto / 2), (ancho / 2, -alto / 2), (ancho / 2, alto / 2), (-ancho / 2, alto / 2)]
        pts = [(cx + u * cos(a) - v * sin(a), cy + u * sin(a) + v * cos(a)) for u, v in esquinas]
        self.polilinea(pts, True, capa)

    def tubo_seccion(self, cx, cy, ancho, alto, espesor, capa="CONTORNO"):
        self.rect_centro(cx, cy, ancho, alto, capa)
        self.rect_centro(cx, cy, ancho - 2 * espesor, alto - 2 * espesor, "DETALLE")

    def circulo(self, centro, radio, capa="CONTORNO"):
        self.msp.add_circle(centro, radio, dxfattribs={"layer": capa})

    def arco(self, centro, radio, inicio, fin, capa="CONTORNO"):
        self.msp.add_arc(centro, radio, inicio, fin, dxfattribs={"layer": capa})

    def eje(self, p1, p2):
        self.linea(p1, p2, "EJES")

    def cruz_centro(self, centro, radio):
        cx, cy = centro
        ext = radio * 1.25
        self.eje((cx - ext, cy), (cx + ext, cy))
        self.eje((cx, cy - ext), (cx, cy + ext))

    # --- textos (alto en mm de papel) -------------------------------------
    def texto(self, x, y, contenido, alto=2.5, alineacion="LEFT", capa="TEXTO", rotacion=0):
        mapa = {
            "LEFT": ezdxf.enums.TextEntityAlignment.BOTTOM_LEFT,
            "CENTER": ezdxf.enums.TextEntityAlignment.BOTTOM_CENTER,
            "RIGHT": ezdxf.enums.TextEntityAlignment.BOTTOM_RIGHT,
            "MIDDLE": ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER,
        }
        t = self.msp.add_text(contenido, height=alto * self.escala,
                              dxfattribs={"layer": capa, "style": "OpenSans", "rotation": rotacion})
        t.set_placement((x, y), align=mapa[alineacion])
        return t

    def titulo_vista(self, x, y, contenido):
        self.texto(x, y, contenido, 3.0, "CENTER")
        ancho_aprox = len(contenido) * 3.0 * 0.55 * self.escala
        self.linea((x - ancho_aprox / 2, y - 0.8 * self.escala), (x + ancho_aprox / 2, y - 0.8 * self.escala), "TEXTO")

    def notas(self, x, y, lineas, alto=2.2, interlineado=1.6):
        for i, linea in enumerate(lineas):
            self.texto(x, y - i * alto * interlineado * self.escala, linea, alto)

    def etiqueta(self, punto, destino, contenido, alto=2.2):
        """Flecha de referencia (leader) del punto al texto."""
        self.linea(punto, destino, "COTAS")
        self.circulo(punto, 0.6 * self.escala, "COTAS")
        alineacion = "LEFT" if destino[0] >= punto[0] else "RIGHT"
        self.texto(destino[0], destino[1] + 0.4 * self.escala, contenido, alto, alineacion)

    # --- cotas --------------------------------------------------------------
    def cota_h(self, p1, p2, y_linea, texto="<>"):
        self.msp.add_linear_dim(base=(p1[0], y_linea), p1=p1, p2=p2, text=texto, dimstyle="COTA",
                                dxfattribs={"layer": "COTAS"}).render()

    def cota_v(self, p1, p2, x_linea, texto="<>"):
        self.msp.add_linear_dim(base=(x_linea, p1[1]), p1=p1, p2=p2, angle=90, text=texto, dimstyle="COTA",
                                dxfattribs={"layer": "COTAS"}).render()

    def cota_alineada(self, p1, p2, distancia, texto="<>"):
        self.msp.add_aligned_dim(p1=p1, p2=p2, distance=distancia, text=texto, dimstyle="COTA",
                                 dxfattribs={"layer": "COTAS"}).render()

    def cota_diametro(self, centro, radio, angulo=45, texto="<>"):
        self.msp.add_diameter_dim(center=centro, radius=radio, angle=angulo, text=texto, dimstyle="COTA",
                                  dxfattribs={"layer": "COTAS"}).render()

    # --- tabla ----------------------------------------------------------
    def tabla(self, xp, yp, encabezado, filas, anchos_papel, alto_fila=4.5, alto_texto=2.0):
        """Tabla anclada por la esquina superior izquierda, en mm de papel."""
        s = self.escala
        total = sum(anchos_papel)
        todas = [encabezado] + filas
        for i, fila in enumerate(todas):
            y_sup = (yp - i * alto_fila) * s
            y_inf = (yp - (i + 1) * alto_fila) * s
            self.linea((xp * s, y_inf), ((xp + total) * s, y_inf), "TEXTO")
            if i == 0:
                self.linea((xp * s, y_sup), ((xp + total) * s, y_sup), "MARCO")
            x = xp
            for celda, ancho in zip(fila, anchos_papel):
                self.texto((x + 1) * s, y_inf + 1.2 * s, str(celda), alto_texto)
                x += ancho
        y_fin = (yp - len(todas) * alto_fila) * s
        x = xp
        for ancho in [0] + anchos_papel:
            x += ancho
            self.linea((x * s, yp * s), (x * s, y_fin), "TEXTO")
        return yp - len(todas) * alto_fila

    # --- marco y rótulo ----------------------------------------------------
    def _marco(self):
        s = self.escala
        self.rect(0, 0, self.ancho, self.alto, "DETALLE")
        self.rect(20 * s, 10 * s, (A3[0] - 30) * s, (A3[1] - 20) * s, "MARCO")
        x0, y0, w = A3[0] - 10 - 180, 10, 180
        filas = [(0, 8), (8, 16), (16, 26), (26, 40)]
        self.rect(x0 * s, y0 * s, w * s, 40 * s, "MARCO")
        for _, y in filas[:-1]:
            self.linea((x0 * s, (y0 + y) * s), ((x0 + w) * s, (y0 + y) * s), "TEXTO")
        for xv in (60, 120):
            self.linea(((x0 + xv) * s, y0 * s), ((x0 + xv) * s, (y0 + 16) * s), "TEXTO")
        escala_txt = f"1:{self.escala:g}"
        self.texto((x0 + 2) * s, (y0 + 2.5) * s, f"ESCALA {escala_txt}  (A3)", 2.2)
        self.texto((x0 + 62) * s, (y0 + 2.5) * s, f"FECHA {date.today():%d/%m/%Y}", 2.2)
        self.texto((x0 + 122) * s, (y0 + 2.5) * s, f"REV. {self.revision}   UNIDADES: mm", 2.2)
        self.texto((x0 + 2) * s, (y0 + 10.5) * s, "DIBUJÓ: build.py (paramétrico)", 2.2)
        self.texto((x0 + 62) * s, (y0 + 10.5) * s, "REVISÓ: ____________", 2.2)
        self.texto((x0 + 122) * s, (y0 + 10.5) * s, "APROBÓ: ____________", 2.2)
        self.texto((x0 + 2) * s, (y0 + 19) * s, self.proyecto, 2.8)
        self.texto((x0 + 2) * s, (y0 + 30) * s, self.titulo, 4.2)
        self.texto((x0 + w - 3) * s, (y0 + 30) * s, self.codigo, 6.0, "RIGHT")

    # --- salida --------------------------------------------------------------
    def guardar(self, carpeta: Path, pdf_conjunto=None) -> Path:
        carpeta.mkdir(parents=True, exist_ok=True)
        base = carpeta / f"{self.codigo}_{self._slug()}"
        self.doc.saveas(base.with_suffix(".dxf"))
        fig = self._figura()
        fig.savefig(base.with_suffix(".pdf"))
        if pdf_conjunto is not None:
            pdf_conjunto.savefig(fig)
        plt.close(fig)
        return base

    def _slug(self) -> str:
        reemplazos = str.maketrans("ÁÉÍÓÚÑáéíóúñ ,/", "AEIOUNaeioun___", "()")
        return "_".join(filter(None, self.titulo.translate(reemplazos).lower().split("_")))

    def _figura(self):
        fig = plt.figure(figsize=(A3[0] / MM_POR_PULGADA, A3[1] / MM_POR_PULGADA))
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_axis_off()
        ax.margins(0)
        ax.set_xlim(0, self.ancho)
        ax.set_ylim(0, self.alto)
        config = Configuration(
            background_policy=BackgroundPolicy.WHITE,
            lineweight_policy=LineweightPolicy.ABSOLUTE,
            lineweight_scaling=1.0,
        )
        Frontend(RenderContext(self.doc), MatplotlibBackend(ax), config=config).draw_layout(
            self.msp, finalize=False)
        ax.set_aspect("equal")
        return fig
