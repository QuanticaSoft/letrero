"""Casos calculados a mano para la Fase 3. Los de KiCad se saltan si no hay salida generada."""
import json
from pathlib import Path

import pytest

import params as p
from calc import datos, led, potencia

SALIDA = Path(__file__).resolve().parents[1] / "salida"


def test_corriente_del_tlc5927_segun_hoja_de_datos():
    # IOUT = 1.26 V x VG / Rext x 15 (CM = 1, VG = 127/128 al encender), SLVS677C
    assert led.corriente_tlc_ma(931) == pytest.approx(1000 * 1.26 * 127 / 128 / 931 * 15)
    assert led.corriente_tlc_ma(1000) == pytest.approx(18.75, abs=0.01)
    assert led.rext_para(led.corriente_tlc_ma(931)) == pytest.approx(931)


def test_luminancia_de_4_led_a_mano():
    # 4 LED x 1.52 cd x (18.75 / 20) x 0.88 / 0.02² m²
    esperado = 4 * 1.52 * 18.75234375 / 20 * 0.88 / 0.0004
    assert led.luminancia(2, 18.75234375, 1.52) == pytest.approx(esperado)
    assert esperado >= 12_000


def test_reduccion_de_corriente_del_led_con_temperatura():
    assert led.corriente_max_led_ma(25) == pytest.approx(p.LED_DERATEO[0][1])
    assert led.corriente_max_led_ma(p.LED_DERATEO[1][0]) == pytest.approx(p.LED_DERATEO[1][1])


def test_e96_y_divisor_del_buck():
    assert potencia.e96(20_000) == 20_000
    assert potencia.e96(35_700) == 35_700
    b = potencia.buck(6.0, 2.7)
    assert b["rfbb_ohm"] == 20_000  # 100 k / 20 k con VFB 1.0 V
    assert b["v_real"] == pytest.approx(6.0)


def test_ancho_de_pista_ipc2221_a_mano():
    # 10 A, dT 10 °C, 2 oz: área = (10 / (0.048 x 10^0.44))^(1/0.725) mil²
    area = (10 / (0.048 * 10 ** 0.44)) ** (1 / 0.725)
    if p.DT_PISTA_C == 10 and p.ESPESOR_COBRE_OZ == 2:
        assert potencia.ancho_pista_mm(10) == pytest.approx(area / 2.74 * 0.0254)


def test_cadena_de_datos_y_pines():
    r = datos.calcular()
    assert r["cadena"]["2 LED"]["bits"] == 7 * 128
    assert r["cadena"]["4 LED"]["bits"] == 7 * 256
    assert not r["gpio_repetidos"] and not r["gpio_invalidos"] and not r["gpio_psram"]
    assert not r["i2c_repetidas"]
    assert len(set(p.I2C_DIRECCIONES.values())) == len(p.I2C_DIRECCIONES)


def test_todas_las_verificaciones_cumplen():
    from calc.resumen import ejecutar

    malas = [c.nombre for _, (_, checks) in ejecutar().items() for c in checks if not c.cumple]
    assert malas == []


def test_agujeros_del_modulo_iguales_en_fase2_y_fase3():
    assert p.AGUJEROS_MODULO == p.fase2.AGUJEROS_MODULO


@pytest.fixture
def modulo():
    ruta = SALIDA / "kicad" / "modulo" / "modulo_conectividad.json"
    if not ruta.exists():
        pytest.skip("falta correr build.py con KiCad")
    return json.loads(ruta.read_text())


def test_cada_driver_tiene_su_rext_y_sus_16_canales(modulo):
    drivers = [r for r, d in modulo.items() if d["valor"].startswith("TLC5927")]
    assert len(drivers) == 16
    for r in drivers:
        pads = modulo[r]["pads"]
        assert len({pads[str(n)] for n in range(5, 21)}) == 16
        assert pads["24"] != pads["1"]


def test_variante_de_2_led_deja_el_grupo_b_sin_montar(modulo):
    # la conectividad se escribe con la primera variante, la del prototipo
    sin_montar = {r for r, d in modulo.items() if d.get("dnp")}
    assert {f"U2{f:02d}" for f in range(1, 9)} <= sin_montar
    assert not any(r.startswith(("U1", "D1")) for r in sin_montar if r[1:].isdigit())
    assert "R302" in sin_montar and "R301" not in sin_montar
    bom_2 = (SALIDA / "bom" / "BOM_modulo_2LED.csv").read_text()
    bom_4 = (SALIDA / "bom" / "BOM_modulo_4LED.csv").read_text()
    assert bom_2.count("TLC5927") and bom_4.count("TLC5927")
    assert "U201" not in bom_2 and "U201" in bom_4
