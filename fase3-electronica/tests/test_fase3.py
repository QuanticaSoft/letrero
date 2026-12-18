"""Casos calculados a mano para la Fase 3. Los de KiCad se saltan si no hay salida generada."""
import json
from pathlib import Path

import pytest

import params as p
from calc import datos, led, potencia

SALIDA = Path(__file__).resolve().parents[1] / "salida"


def test_corriente_del_tlc592x_segun_hoja_de_datos():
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
    # 10 A en capa externa: área = (I / (0.048 x dT^0.44))^(1/0.725) mil², espesor 1.37 mil por oz
    area = (10 / (0.048 * p.DT_PISTA_C ** 0.44)) ** (1 / 0.725)
    assert potencia.ancho_pista_mm(10) == pytest.approx(area / (1.37 * p.ESPESOR_COBRE_OZ) * 0.0254)


def test_bus_de_24v_del_modulo_cabe_y_aguanta_la_columna():
    i_columna = potencia.calcular()["columnas"]["4 LED"]["i_columna_a"]
    assert potencia.ancho_pista_mm(i_columna) <= p.ANCHO_BUS_24V_MM <= p.ANCHO_PISTA_BUS_MAX_MM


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
    drivers = [r for r, d in modulo.items() if d["valor"].startswith("TLC592")]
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
    assert bom_2.count("TLC5926") and bom_4.count("TLC5926")
    assert "U201" not in bom_2 and "U201" in bom_4


def test_microstrip_de_50_ohm_a_mano():
    # IPC-2141 con h = 0.2104 mm, εr = 4.4, t = 0.035 mm: 87/√5.81 · ln(5.98·0.2104 / (0.8·0.35 + 0.035))
    z = 87 / 5.81 ** 0.5 * __import__("math").log(5.98 * 0.2104 / (0.8 * 0.35 + 0.035))
    assert potencia.z_microstrip_ohm(0.35) == pytest.approx(z)
    assert z == pytest.approx(50, abs=0.5)
    assert potencia.ancho_microstrip_mm(z) == pytest.approx(0.35)


def test_huella_del_a7670_segun_hoja_de_diseno():
    from circuitos import huellas

    pads = huellas.pads_a7670()
    assert len(pads) == 88
    numeros = sorted(int(n) for n, *_ in pads)
    assert numeros == list(range(1, 89))


def test_clases_del_dsn_separan_las_redes_anchas():
    from pcb import ruteo

    dsn = ('(network\n    (class kicad_default "" +24V GND SDA\n      (circuit\n        (use_via "Via[0-3]_600:300_um")\n'
           '      )\n      (rule\n        (width 250)\n        (clearance 200)\n      )\n    )\n  )')
    salida = ruteo.clases_dsn(dsn, {"+24V": 1.0}, 0.2)
    assert '(class ancho_1000 +24V' in salida and "(width 1000)" in salida
    assert '(class kicad_default "" GND SDA' in salida


@pytest.mark.skipif(not (SALIDA / "kicad" / "controlador" / "controlador_conectividad.json").exists(),
                    reason="sin salida de KiCad")
def test_colocacion_del_controlador_no_deja_piezas_sueltas():
    from pcb.colocacion_controlador import plan

    conect = json.loads((SALIDA / "kicad" / "controlador" / "controlador_conectividad.json").read_text(encoding="utf-8"))
    pl = plan(conect)
    colocadas = set(pl["fijos"]) | {r for g in pl["grupos"] for r in g["refs"]}
    assert pl["sueltos"] == [] and colocadas == set(conect)


@pytest.mark.skipif(not (SALIDA / "kicad" / "controlador" / "controlador_conectividad.json").exists(),
                    reason="sin salida de KiCad")
def test_colocacion_del_controlador_no_repite_piezas():
    from pcb.colocacion_controlador import plan

    conect = json.loads((SALIDA / "kicad" / "controlador" / "controlador_conectividad.json").read_text(encoding="utf-8"))
    pl = plan(conect)
    en_filas = [r for g in pl["grupos"] for r in g["refs"]]
    assert len(en_filas) == len(set(en_filas)) and not set(en_filas) & set(pl["fijos"])
