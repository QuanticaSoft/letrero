# Memoria de cálculo: Fase 1, chata

> Generada por `fase1-chata/build.py` el 17/12/2026. No editar a mano: cambiar `params.py` y regenerar.

Criterios y supuestos: ver [criterios.md](criterios.md).

## Resumen de verificaciones

| Grupo | Verificación | Valor | Límite | Unidad | Estado | Nota |
|---|---|---:|---:|---|---|---|
| Pesos y centro de gravedad | Peso bruto | 818.31 | 1000.00 | kg | ✅ Cumple | Con freno de inercia |
| Pesos y centro de gravedad | Freno de inercia cuando el peso pasa de 750 kg | 818.31 | 750.00 | kg | ✅ Cumple | Freno incluido |
| Pesos y centro de gravedad | Carga en la lanza (mín.) | 8.67 | 7.00 | % | ✅ Cumple |  |
| Pesos y centro de gravedad | Carga en la lanza (máx.) | 8.67 | 12.00 | % | ✅ Cumple |  |
| Pesos y centro de gravedad | Carga en el eje | 747.38 | 1500.00 | kg | ✅ Cumple |  |
| Pesos y centro de gravedad | Altura de transporte | 2525.00 | 2600.00 | mm | ✅ Cumple |  |
| Pesos y centro de gravedad | Altura libre de la pantalla en operación | 2100.00 | 2100.00 | mm | ✅ Cumple |  |
| Viento y vuelco | FS al vuelco con 80 km/h | 1.79 | 1.50 | - | ✅ Cumple | Ángulo crítico: 5° |
| Viento y vuelco | FS al vuelco con 100 km/h | 1.15 | 1.00 | - | ✅ Cumple | Por encima de este viento hay que bajar la pantalla |
| Mástil | Flexión del mástil exterior en la base (100 km/h) | 92.07 | 189.82 | MPa | ✅ Cumple |  |
| Mástil | Flexión del mástil interior en el solape | 40.90 | 189.82 | MPa | ✅ Cumple |  |
| Mástil | Flexión de la camisa de giro | 45.93 | 189.82 | MPa | ✅ Cumple |  |
| Mástil | Solape del mástil en operación | 500.00 | 500.00 | mm | ✅ Cumple |  |
| Mástil | Flecha en la punta (80 km/h) | 12.89 | 28.96 | mm | ✅ Cumple |  |
| Mástil | Corte del pasador de giro | 25.35 | 124.00 | MPa | ✅ Cumple |  |
| Mástil | Corte del pasador de altura (carga dinámica) | 9.82 | 124.00 | MPa | ✅ Cumple |  |
| Mástil | FS del winche | 2.71 | 1.50 | - | ✅ Cumple |  |
| Mástil | FS del cable | 9.44 | 5.00 | - | ✅ Cumple |  |
| Chasis y estabilizadores | Flexión de los largueros (factor dinámico 2) | 34.13 | 189.82 | MPa | ✅ Cumple | x = 604 mm |
| Chasis y estabilizadores | Flexión de la lanza en A | 27.68 | 189.82 | MPa | ✅ Cumple | x = 1508 mm |
| Chasis y estabilizadores | Flexión de los travesaños del mástil (viento extremo) | 140.93 | 189.82 | MPa | ✅ Cumple |  |
| Chasis y estabilizadores | Flexión del brazo estabilizador | 153.36 | 189.82 | MPa | ✅ Cumple |  |
| Chasis y estabilizadores | Flexión de la camisa del estabilizador | 114.89 | 189.82 | MPa | ✅ Cumple |  |

## Pesos y centro de gravedad

| Resultado | Valor |
|---|---:|
| `masa_total_kg` | 818.31 |
| `cg_transporte` | 282 / 21 / 918 |
| `cg_operacion` | 282 / 21 / 1206 |
| `carga_lanza_kg` | 70.93 |
| `carga_lanza_frac` | 0.09 |
| `carga_eje_kg` | 747.38 |
| `altura_transporte` | 2 525.00 |
| `altura_libre_pantalla` | 2100 |
| `masa_movil_kg` | 201.18 |

## Viento y vuelco

| Resultado | Valor |
|---|---:|
| `q_operacion_pa` | 302.47 |
| `q_extremo_pa` | 472.61 |
| `fuerza_operacion_n` | 1 806.19 |
| `momento_operacion_nm` | 5 228.02 |
| `fuerza_extremo_n` | 2 822.17 |
| `momento_extremo_nm` | 8 168.78 |
| `fs_operacion` | 1.79 |
| `angulo_critico_operacion` | 5 |
| `fs_extremo` | 1.15 |
| `angulo_critico_extremo` | 5 |

Áreas expuestas al viento (pantalla elevada):

| Elemento | Área (m²) | Cf | Altura del centro (mm) |
|---|---:|---:|---:|
| Pantalla | 2.86 | 1.2 | 2750 |
| Arreglo solar (proyectado) | 1.65 | 1.2 | 3640 |
| Cajón de baterías | 0.17 | 1.2 | 755 |
| Mástil exterior expuesto | 0.18 | 2.0 | 1362 |

## Mástil

| Resultado | Valor |
|---|---:|
| `tension_admisible_mpa` | 189.82 |
| `cortante_base_n` | 2 725.47 |
| `momento_base_nm` | 6 395.08 |
| `tension_base_mpa` | 92.07 |
| `momento_solape_nm` | 1 933.06 |
| `tension_interior_mpa` | 40.90 |
| `tension_camisa_giro_mpa` | 45.93 |
| `solape_mm` | 500 |
| `reaccion_pastilla_n` | 6 591.60 |
| `flecha_operacion_mm` | 12.89 |
| `flecha_admisible_mm` | 28.96 |
| `torsion_nm` | 713.68 |
| `tau_pasador_giro_mpa` | 25.35 |
| `tau_pasador_altura_mpa` | 9.82 |
| `tau_adm_pasador_mpa` | 124.00 |
| `masa_movil_kg` | 201.18 |
| `fs_winche` | 2.71 |
| `fs_cable` | 9.44 |

## Chasis y estabilizadores

| Resultado | Valor |
|---|---:|
| `tension_admisible_mpa` | 189.82 |
| `momento_chasis_nm` | 1 530.48 |
| `x_momento_chasis` | 604.38 |
| `tension_larguero_mpa` | 34.13 |
| `momento_lanza_nm` | 1 265.65 |
| `x_momento_lanza` | 1 507.50 |
| `tension_lanza_mpa` | 27.68 |
| `fuerza_par_mastil_n` | 21 316.94 |
| `tension_travesano_mastil_mpa` | 140.93 |
| `reaccion_gato_n` | 6 020.70 |
| `tension_brazo_estab_mpa` | 153.36 |
| `tension_camisa_estab_mpa` | 114.89 |

## Masas (transporte)

| Código | kg | x | y | z |
|---|---:|---:|---:|---:|
| EQ-03 | 100.0 | 605 | 0 | 720 |
| EQ-01 | 81.0 | -150 | 190 | 1580 |
| CO-01 | 56.0 | 0 | 0 | 346 |
| CH-05 | 49.6 | 265 | 0 | 410 |
| EQ-02 | 43.0 | -150 | 0 | 2490 |
| CH-01 | 33.9 | 250 | 0 | 500 |
| CH-06 | 33.2 | 265 | 0 | 410 |
| CB-01 | 31.6 | 605 | 0 | 755 |
| CO-02 | 30.0 | 0 | 0 | 306 |
| CH-08 | 28.9 | -150 | 0 | 500 |
| CO-06 | 26.0 | 265 | 0 | 350 |
| MA-05 | 24.7 | -150 | 0 | 1472 |
| MA-02 | 23.7 | -150 | 0 | 500 |
| LA-01 | 23.5 | 2250 | 0 | 490 |
| MA-06 | 20.5 | -150 | 0 | 1500 |
| CH-02 | 16.3 | 250 | 0 | 500 |
| CH-03 | 16.3 | 50 | 0 | 500 |
| SO-03 | 15.7 | -150 | 0 | 2470 |
| MA-03 | 15.1 | -150 | 0 | 612 |
| CO-04 | 14.0 | 3125 | 0 | 470 |
| CO-03 | 12.0 | 0 | 0 | 506 |
| EQ-04 | 12.0 | 605 | 0 | 820 |
| CB-02 | 11.1 | 605 | 0 | 910 |
| SO-01 | 10.8 | -150 | 0 | 2470 |
| BA-02 | 10.6 | -150 | 95 | 1580 |
| MA-07 | 9.3 | -150 | 80 | 2356 |
| BA-01 | 8.9 | -150 | 95 | 2310 |
| MA-01 | 8.5 | -150 | 0 | 450 |
| CO-05 | 7.0 | 2500 | 0 | 500 |
| MA-04 | 6.5 | -150 | 0 | 450 |
| LA-02 | 6.3 | 3000 | 0 | 490 |
| CO-12 | 6.0 | -150 | 0 | 1200 |
| CO-07 | 5.0 | -150 | -120 | 1100 |
| CH-04 | 4.9 | 605 | 0 | 575 |
| CO-09 | 3.0 | -1000 | 0 | 500 |
| CO-10 | 3.0 | 2400 | 0 | 500 |
| CH-07 | 2.8 | 0 | 0 | 550 |
| CO-08 | 2.5 | -150 | 0 | 1700 |
| LA-03 | 2.1 | 1500 | 0 | 500 |
| CO-11 | 1.5 | -150 | 0 | 1500 |
| SO-02 | 1.4 | -150 | 0 | 2410 |
