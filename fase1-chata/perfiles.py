"""Catálogo de perfiles de acero estructural (unidades: mm, kg).

Las propiedades de los tubos se calculan con esquinas vivas. Así se sobrestima
el área en menos del 3 % frente a las tablas ASTM A500, que usan esquinas
redondeadas. Ese margen es aceptable para la etapa de diseño.
"""
from dataclasses import dataclass
from math import pi

DENSIDAD_ACERO = 7.85e-6  # kg/mm³
E_ACERO = 200_000  # MPa


@dataclass(frozen=True)
class Material:
    nombre: str
    fy: float  # MPa
    fu: float  # MPa


A36 = Material("ASTM A36", 250, 400)
A500_B = Material("ASTM A500 Gr.B", 317, 400)
SAE_1045 = Material("SAE 1045 (pasadores)", 310, 565)


@dataclass(frozen=True)
class Perfil:
    nombre: str
    area: float  # mm²
    ix: float  # mm⁴ (eje fuerte)
    iy: float  # mm⁴
    alto: float  # mm (dirección del eje fuerte)
    ancho: float  # mm
    material: Material
    espesor: float = 0.0

    @property
    def wx(self) -> float:
        return self.ix / (self.alto / 2)

    @property
    def wy(self) -> float:
        return self.iy / (self.ancho / 2)

    @property
    def kg_m(self) -> float:
        return self.area * DENSIDAD_ACERO * 1000


def tubo_rect(alto: float, ancho: float, espesor: float, material: Material = A500_B) -> Perfil:
    ai, bi = alto - 2 * espesor, ancho - 2 * espesor
    area = alto * ancho - ai * bi
    ix = (ancho * alto**3 - bi * ai**3) / 12
    iy = (alto * ancho**3 - ai * bi**3) / 12
    nombre = f"Tubo {alto:g}x{ancho:g}x{espesor:g}"
    return Perfil(nombre, area, ix, iy, alto, ancho, material, espesor)


def tubo_redondo(diam_ext: float, espesor: float, material: Material = A500_B) -> Perfil:
    di = diam_ext - 2 * espesor
    area = pi / 4 * (diam_ext**2 - di**2)
    i = pi / 64 * (diam_ext**4 - di**4)
    return Perfil(f"Tubo Ø{diam_ext:g}x{espesor:g}", area, i, i, diam_ext, diam_ext, material, espesor)


def planchuela(ancho: float, espesor: float, material: Material = A36) -> Perfil:
    return Perfil(
        f"Pl. {ancho:g}x{espesor:g}",
        ancho * espesor,
        espesor * ancho**3 / 12,
        ancho * espesor**3 / 12,
        ancho,
        espesor,
        material,
    )


def kg_chapa(largo: float, ancho: float, espesor: float) -> float:
    return largo * ancho * espesor * DENSIDAD_ACERO
