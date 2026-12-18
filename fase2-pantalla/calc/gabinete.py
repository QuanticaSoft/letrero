"""Gabinete de aluminio: peso, ventana de policarbonato y montantes."""
import params as p
from calc import Verificacion, menor_o_igual
from calc.optica_consumo import calcular as calcular_optica

# Roark, placa rectangular simplemente apoyada con carga uniforme (nu = 0.3):
# a/b -> (beta para la tensión, alfa para la flecha)
ROARK = [(1.0, 0.2874, 0.0444), (1.2, 0.3762, 0.0616), (1.4, 0.4530, 0.0770), (1.6, 0.5172, 0.0906),
         (1.8, 0.5688, 0.1017), (2.0, 0.6102, 0.1110), (3.0, 0.7134, 0.1335), (4.0, 0.7410, 0.1400),
         (5.0, 0.7476, 0.1417), (1e9, 0.7500, 0.1421)]
CF_PLACA = 1.2
MARGEN_VENTANA = 10  # el vano de la ventana excede el área activa en 10 mm por lado
RIEL_KG_M = 0.324  # perfil C de aluminio de 30x15x2
REFUERZO_KG_M = (40 * 40 - 36 * 36) * 2.7e-6 * 1000  # tubo de aluminio de 40x40x2
MARCO_VENTANA_KG_M = 0.31  # ángulo de aluminio de 30x30x2


def coeficientes_roark(relacion: float) -> tuple[float, float]:
    for (r0, b0, a0), (r1, b1, a1) in zip(ROARK, ROARK[1:]):
        if r0 <= relacion <= r1:
            t = (relacion - r0) / (r1 - r0)
            return b0 + t * (b1 - b0), a0 + t * (a1 - a0)
    raise ValueError(f"relación a/b fuera de rango: {relacion}")


def ventana() -> dict:
    q = 0.5 * p.DENSIDAD_AIRE * (p.V_VIENTO_DISENO_KMH / 3.6) ** 2 * CF_PLACA / 1e6  # MPa
    b = p.MODULO_MM[0] - p.MONTANTE_ANCHO  # luz libre entre montantes
    a = p.AREA_ACTIVA[1] + 2 * MARGEN_VENTANA
    beta, alfa = coeficientes_roark(a / b)
    t = p.ESPESOR_POLICARBONATO
    largo = a
    w = q * p.MODULO_MM[0]  # N/mm sobre cada montante
    m = w * largo**2 / 8
    modulo_resistente = p.MONTANTE_ANCHO * p.MONTANTE_PROF**2 / 6
    holgura = p.y_ventana()[0] - p.profundidad("Visera de la máscara")
    return {
        "holgura_visera_ventana_mm": holgura,
        "holgura_led_ventana_mm": p.y_ventana()[0] - p.profundidad("LED ovalado de 5 mm"),
        "presion_mpa": q,
        "panel_mm": (b, a),
        "tension_pc_mpa": beta * q * b**2 / t**2,
        "flecha_pc_mm": alfa * q * b**4 / (p.E_POLICARBONATO * t**3),
        "montantes": p.MODULOS[0] - 1,
        "tension_montante_mpa": m / modulo_resistente,
    }


def pesos(fuentes: int, alto_oreja: float) -> dict[str, float]:
    al, ancho, alto, prof = p.ESPESOR_CHAPA_AL, p.GABINETE_ANCHO, p.GABINETE_ALTO, p.GABINETE_PROF
    vano = (p.AREA_ACTIVA[0] + 2 * MARGEN_VENTANA, p.AREA_ACTIVA[1] + 2 * MARGEN_VENTANA)
    return {
        "Módulos LED P20": p.MODULOS[0] * p.MODULOS[1] * p.MASA_MODULO_KG,
        "Chapa trasera de aluminio": ancho * alto * al * p.DENSIDAD_AL,
        "Laterales de aluminio": 2 * (ancho + alto) * prof * al * p.DENSIDAD_AL,
        "Rieles de módulos": (p.MODULOS[1] + 1) * p.AREA_ACTIVA[0] / 1000 * RIEL_KG_M,
        "Refuerzos traseros": len(p.REFUERZOS_X) * alto / 1000 * REFUERZO_KG_M,
        "Orejas de fijación": 2 * p.OREJA["ancho"] * alto_oreja * p.OREJA["espesor"] * p.DENSIDAD_AL,
        "Marco de la ventana": 2 * (ancho + alto) / 1000 * MARCO_VENTANA_KG_M,
        "Montantes de la ventana": (p.MODULOS[0] - 1) * vano[1] * p.MONTANTE_ANCHO * p.MONTANTE_PROF * p.DENSIDAD_AL,
        "Policarbonato": vano[0] * vano[1] * p.ESPESOR_POLICARBONATO * p.DENSIDAD_PC,
        "Fuentes DC-DC": fuentes * p.MASA_FUENTE_KG,
        "Controlador": p.MASA_CONTROLADOR_KG,
        "Cableado": p.MASA_CABLEADO_KG,
        "Herrajes y burletes": p.MASA_HERRAJES_KG,
    }


def calcular() -> dict:
    optica = calcular_optica()
    from calc.acople_fase1 import alto_oreja  # importación tardía: acople_fase1 importa este módulo
    desglose = pesos(optica["fuentes"], alto_oreja())
    return {"peso_kg": sum(desglose.values()), "desglose_peso": desglose, **ventana(),
            "borde_lateral_mm": p.BORDE_LATERAL, "borde_vertical_mm": p.BORDE_VERTICAL}


def verificar(r: dict) -> list[Verificacion]:
    adm_al = p.FY_ALUMINIO_6063_T5 / p.FACTOR_SEGURIDAD
    return [
        menor_o_igual(f"Tensión del policarbonato ({p.V_VIENTO_DISENO_KMH} km/h)", r["tension_pc_mpa"],
                      p.TENSION_ADM_POLICARBONATO, "MPa"),
        menor_o_igual("Flecha del policarbonato + holgura mínima frente al espacio libre",
                      r["flecha_pc_mm"] + p.HOLGURA_MIN_VENTANA, r["holgura_visera_ventana_mm"], "mm",
                      "Teoría lineal: sobrestima la flecha real"),
        menor_o_igual("Flexión de los montantes", r["tension_montante_mpa"], adm_al, "MPa"),
        Verificacion("Bordes del gabinete ≥ 60 mm (marco y burlete)", min(r["borde_lateral_mm"], r["borde_vertical_mm"]),
                     60, "mm", min(r["borde_lateral_mm"], r["borde_vertical_mm"]) >= 60),
    ]
