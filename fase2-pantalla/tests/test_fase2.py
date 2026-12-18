import pytest

import params as p
from calc import acople_fase1, gabinete, legibilidad, optica_consumo
from matriz.fuentes import GLIFOS, caracteres_por_linea, dibujar_caracter, normalizar
from matriz.lienzo import Lienzo
from matriz.mensajes import CATALOGO, Mensaje, TextoDemasiadoLargo, componer


def test_matriz_p20():
    assert p.MATRIZ == (96, 56)
    assert p.AREA_ACTIVA == (1920, 1120)
    assert (p.BORDE_LATERAL, p.BORDE_VERTICAL) == (140, 90)


def test_segmento_horizontal_de_ancho_2_enciende_dos_filas():
    l = Lienzo(12, 6)
    l.segmento((2, 3), (9, 3), 2)
    # los extremos son redondeados con radio 1: encienden de la columna 1 a la 9
    assert l.encendidos() == 2 * 9
    assert l.px[2][1] and l.px[3][9] and not l.px[2][0] and not l.px[2][10]
    assert not l.px[1][5] and not l.px[4][5]


@pytest.mark.parametrize("fuente", [p.FUENTE_URBANA, p.FUENTE_CARRETERA])
def test_cada_glifo_queda_dentro_de_su_caja(fuente):
    w, h = fuente["columnas"], fuente["filas"]
    for c, trazos in GLIFOS.items():
        grande = Lienzo(w + 6, h + 6)
        dibujar_caracter(grande, c, 3, 3, fuente)
        exacto = Lienzo(w, h)
        dibujar_caracter(exacto, c, 0, 0, fuente)
        assert grande.encendidos() == exacto.encendidos(), f"'{c}' se sale de la caja"
        assert (exacto.encendidos() > 0) == bool(trazos), c


def test_normalizar_quita_tildes_y_conserva_la_enie():
    assert normalizar("Desvío, niño!") == "DESVIO, NIÑO!"
    assert normalizar("€") == "?"


def test_caracteres_por_linea():
    assert caracteres_por_linea(p.FUENTE_URBANA, 96) == 8  # 8*10 + 7*2 = 94
    assert caracteres_por_linea(p.FUENTE_CARRETERA, 96) == 6  # 6*14 + 5*2 = 94


def test_catalogo_se_compone_y_texto_largo_se_rechaza():
    for m in CATALOGO:
        assert componer(m).encendidos() > 0
    with pytest.raises(TextoDemasiadoLargo):
        componer(Mensaje("largo", ["NUEVE CAR"], "urbana"))
    with pytest.raises(TextoDemasiadoLargo):
        componer(Mensaje("lineas", ["A", "B", "C"], "carretera"))


def test_legibilidad_a_mano():
    r = legibilidad.calcular()
    assert r["urbana"]["altura_letra_mm"] == 16 * 20
    assert r["carretera"]["altura_letra_mm"] == 23 * 20
    assert r["carretera"]["distancia_fhwa_m"] == pytest.approx(460 / 25.4 * 12.192, rel=1e-3)


def test_brillo_por_pixel_a_mano():
    r = optica_consumo.calcular()
    assert r["intensidad_pixel_cd"] == pytest.approx(12_000 * 0.02**2 / 0.88)
    assert r["leds_totales"] == 96 * 56 * 4
    # 4 LED de 1.52 cd a 20 mA: cada uno aporta un cuarto de la intensidad del píxel
    assert r["corriente_led_ma"] == pytest.approx(20 * (12_000 * 0.02**2 / 0.88 / 4) / 1.52)
    assert r["potencia_pico_w"] == pytest.approx(96 * 56 * 2 * 6 * r["corriente_led_ma"] / 1000 / 0.9)


def test_agujeros_del_modulo_fuera_de_las_filas_de_led():
    for x, y in p.AGUJEROS_MODULO:
        assert abs(y) == 60  # franja entre filas 0-1 y 6-7
        assert abs(y) + 4 <= p.MODULO_MM[1] / 2 - 20 + p.RIEL["ancho"] / 2  # el riel cubre el agujero


def test_roark_en_los_puntos_de_tabla():
    assert gabinete.coeficientes_roark(1.0) == pytest.approx((0.2874, 0.0444))
    assert gabinete.coeficientes_roark(2.0) == pytest.approx((0.6102, 0.1110))


def test_agujeros_del_bastidor_espejados_al_frente():
    agujeros = acople_fase1.agujeros_en_gabinete()
    assert len(agujeros) == 10
    assert {x for x, _, u in agujeros if u == "poste"} == {-600, 600}
    assert acople_fase1.perno_viga_sobre_techo() == pytest.approx(90)
