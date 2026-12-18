from math import isclose

import pytest

import params as p
from calc import viento_volcamiento as vv
from calc.chasis import momentos_longitudinales
from calc.mastil import momento_en
from calc.pesos_cg import MasaPuntual, carga_lanza, centro_gravedad
from calc.resumen import ejecutar
from perfiles import tubo_rect, tubo_redondo


def test_propiedades_tubo_rectangular_coinciden_con_calculo_manual():
    t = tubo_rect(100, 50, 3)
    assert isclose(t.area, 5000 - 94 * 44)
    assert isclose(t.ix, (50 * 100**3 - 44 * 94**3) / 12)
    assert isclose(t.kg_m, 864 * 7.85e-3, rel_tol=1e-9)


def test_tubo_redondo_schedule_40_de_6_pulgadas_pesa_lo_que_dice_la_tabla():
    # Tabla ASME B36.10: 6" SCH40 = 28.26 kg/m
    assert isclose(tubo_redondo(168.3, 7.11).kg_m, 28.26, rel_tol=0.01)


def test_presion_dinamica_a_100_kmh():
    assert isclose(vv.presion_dinamica(100), 0.5 * 1.225 * (100 / 3.6) ** 2)
    assert isclose(vv.presion_dinamica(100), 472.6, rel_tol=1e-3)


def test_centro_de_gravedad_de_dos_masas():
    kg, x, y, z = centro_gravedad([MasaPuntual("a", 1, 0, 0, 0), MasaPuntual("b", 3, 400, 0, 100)])
    assert (kg, x, y, z) == (4, 300, 0, 75)


def test_carga_en_lanza_por_equilibrio_de_momentos():
    assert isclose(carga_lanza(1000, p.X_ENGANCHE / 10), 100)


def test_brazo_estabilizador_lateral_es_la_distancia_al_gato():
    assert isclose(vv.brazo_estabilizador((0, 0), 90), p.Y_GATO_DESPLEGADO)
    assert isclose(vv.brazo_estabilizador((0, 0), 180), -min(p.ESTAB_X_TRAS))


def test_momento_del_viento_en_una_seccion():
    area = vv.AreaViento("placa", 1, 1, 1000)
    assert momento_en(0, [(area, 100)]) == (100, 100_000)
    assert momento_en(1500, [(area, 100)]) == (0, 0)


def test_viga_simple_con_carga_central_da_fl_sobre_4():
    masa = MasaPuntual("c", 100, p.X_ENGANCHE / 2, 0, 0)
    diagrama = momentos_longitudinales([masa], pasos=1000)
    f = 100 * p.G * p.FACTOR_DINAMICO_CAMINO
    m_max = max(abs(m) for _, m in diagrama)
    assert isclose(m_max, f * p.X_ENGANCHE / 4, rel_tol=1e-3)


def test_el_diseno_actual_cumple_todas_las_verificaciones():
    fallas = [c.nombre for _, checks in ejecutar().values() for c in checks if not c.cumple]
    assert fallas == []


@pytest.mark.parametrize("pantalla_kg", [70, 81, 95, 150])
def test_estabilidad_con_el_rango_de_peso_de_pantalla(pantalla_kg, monkeypatch):
    # La rev. B debe tolerar el error de la estimación de peso de la Fase 2 en los dos sentidos
    import params
    from calc import pesos_cg, viento_volcamiento

    monkeypatch.setattr(params, "PANTALLA_KG", pantalla_kg)
    for modulo in (pesos_cg, viento_volcamiento):
        fallas = [c.nombre for c in modulo.verificar(modulo.calcular()) if not c.cumple]
        assert not fallas, fallas
