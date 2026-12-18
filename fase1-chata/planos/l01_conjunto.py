import params as p
from calc.pesos_cg import calcular as calcular_pesos
from calc.viento_volcamiento import calcular as calcular_viento
from planos import vistas
from comun.lamina import Lamina
from planos.comun import PROYECTO, REVISION

ESCALA = 40


def dibujar() -> Lamina:
    l = Lamina("L-01", "Conjunto general", ESCALA, PROYECTO, REVISION)
    s = ESCALA
    pesos, viento = calcular_pesos(), calcular_viento()

    # Lateral en transporte (arriba izquierda)
    ox, oy = (32 + 1400 / s) * s, 172 * s
    vistas.lateral(l, ox, oy, p.PANTALLA_Z_INF_TRANSPORTE, desplegado=False)
    l.titulo_vista(ox + 1100, oy + 2950, "VISTA LATERAL — TRANSPORTE")
    l.cota_h((ox + p.CHASIS_X_TRAS, oy), (ox + p.X_ENGANCHE, oy), oy - 300)
    l.cota_h((ox + p.CHASIS_X_TRAS, oy), (ox, oy), oy - 550)
    l.cota_h((ox, oy), (ox + p.X_ENGANCHE, oy), oy - 550)
    h_tr = pesos["altura_transporte"]
    l.cota_v((ox + p.MASTIL_X + p.SOLAR_ARREGLO_LARGO / 2, oy + h_tr),
             (ox + p.CHASIS_X_TRAS, oy), ox + p.CHASIS_X_TRAS - 300)

    # Lateral en operación (arriba centro)
    ox2, oy2 = (178 + 1400 / s) * s, 150 * s
    vistas.lateral(l, ox2, oy2, p.PANTALLA_Z_INF_OPERACION, desplegado=True)
    tope = p.Z_TOPE_INT_OPER
    l.titulo_vista(ox2 + 1100, oy2 + tope + 1150, "VISTA LATERAL — OPERACIÓN")
    x_dorso = p.MASTIL_X - p.Y_DORSO_PANTALLA - p.PANTALLA_PROF
    l.cota_v((ox2 + x_dorso, oy2 + p.PANTALLA_Z_INF_OPERACION), (ox2 + p.CHASIS_X_TRAS, oy2),
             ox2 + p.CHASIS_X_TRAS - 300)
    l.cota_v((ox2 + x_dorso, oy2 + p.PANTALLA_Z_INF_OPERACION + p.PANTALLA_ALTO),
             (ox2 + x_dorso, oy2 + p.PANTALLA_Z_INF_OPERACION), ox2 + p.CHASIS_X_TRAS - 300)
    l.cota_v((ox2 + p.MASTIL_X, oy2 + tope), (ox2 + p.MASTIL_X, oy2), ox2 + p.X_ENGANCHE + 300)
    l.etiqueta((ox2 + p.MASTIL_X, oy2 + 1300), (ox2 + 1400, oy2 + 1900), "MÁSTIL TELESCÓPICO")
    l.etiqueta((ox2 + p.X_RUEDA_JOCKEY, oy2 + 100), (ox2 + 2900, oy2 + 900), "RUEDA JOCKEY")

    # Posterior en operación (arriba derecha)
    ox3, oy3 = 362 * s, 150 * s
    vistas.posterior(l, ox3, oy3, p.PANTALLA_Z_INF_OPERACION, desplegado=True)
    l.titulo_vista(ox3, oy3 + tope + 1150, "VISTA POSTERIOR — OPERACIÓN")
    l.cota_h((ox3 - p.Y_GATO_DESPLEGADO, oy3), (ox3 + p.Y_GATO_DESPLEGADO, oy3), oy3 - 300,
             f"{2 * p.Y_GATO_DESPLEGADO:.0f} (GATOS)")
    l.cota_h((ox3 - p.PANTALLA_ANCHO / 2, oy3 + 3400), (ox3 + p.PANTALLA_ANCHO / 2, oy3 + 3400),
             oy3 + tope + 700)

    # Planta en operación (abajo izquierda)
    ox4, oy4 = (32 + 1400 / s) * s, 95 * s
    vistas.planta(l, ox4, oy4, desplegado=True)
    l.titulo_vista(ox4 + 1100, oy4 + 1900, "PLANTA — OPERACIÓN (GATOS EXTENDIDOS)")
    l.cota_v((ox4 + p.CHASIS_X_TRAS, oy4 + vistas.ancho_total() / 2),
             (ox4 + p.CHASIS_X_TRAS, oy4 - vistas.ancho_total() / 2), ox4 + p.CHASIS_X_TRAS - 450,
             f"{vistas.ancho_total():.0f} (TRANSP.)")
    l.cota_h((ox4 + p.ESTAB_X_TRAS[0], oy4 + p.Y_GATO_DESPLEGADO),
             (ox4 + p.ESTAB_X_DEL[0], oy4 + p.Y_GATO_DESPLEGADO), oy4 + p.Y_GATO_DESPLEGADO + 250)

    # Datos principales (abajo derecha, sobre el rótulo)
    xg, _, zg = pesos["cg_transporte"]
    filas = [
        ["Peso bruto estimado", f"{pesos['masa_total_kg']:.0f} kg"],
        ["Carga en la lanza", f"{pesos['carga_lanza_kg']:.0f} kg ({pesos['carga_lanza_frac'] * 100:.1f} %)"],
        ["Carga en el eje", f"{pesos['carga_eje_kg']:.0f} kg (eje de {p.EJE_CAPACIDAD_KG} kg)"],
        ["CG en transporte (X, Z)", f"{xg:.0f} / {zg:.0f} mm"],
        ["Altura de transporte", f"{pesos['altura_transporte']:.0f} mm"],
        ["Ancho de transporte", f"{vistas.ancho_total():.0f} mm"],
        ["Largo total", f"{p.X_ENGANCHE - p.CHASIS_X_TRAS:.0f} mm"],
        ["Pantalla", f"{p.PANTALLA_ANCHO} x {p.PANTALLA_ALTO} mm"],
        ["Altura libre bajo la pantalla", f"{p.PANTALLA_Z_INF_OPERACION} mm"],
        ["Carrera del mástil", f"{p.CARRERA_MASTIL:.0f} mm (winche manual)"],
        ["Giro de la pantalla", f"360°, trabas cada {360 // p.DISCO_GIRO_AGUJEROS}°"],
        [f"FS al vuelco con {p.V_VIENTO_OPERACION_KMH} km/h", f"{viento['fs_operacion']:.2f}"],
        [f"FS al vuelco con {p.V_VIENTO_EXTREMO_KMH} km/h", f"{viento['fs_extremo']:.2f}"],
        ["Freno", "De inercia (acoplador de empuje)" if p.FRENO_INERCIA else "Sin freno"],
    ]
    y = l.tabla(232, 136, ["DATOS PRINCIPALES", "VALOR"], filas, [62, 66], alto_fila=4.6)
    l.notas(234 * s, (y - 5) * s, [
        "NOTAS:",
        f"1. Con viento mayor a {p.V_VIENTO_OPERACION_KMH} km/h, bajar la pantalla y poner el panel solar en horizontal.",
        "2. Desplegar y nivelar los 4 gatos ANTES de elevar el mástil.",
        "3. Línea naranja: partes móviles (pantalla, arreglo solar).",
    ], alto=2.0)
    return l
