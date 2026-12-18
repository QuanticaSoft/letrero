# Fase 1: criterios de diseño de la chata

Todos los valores numéricos viven en `fase1-chata/params.py`. Los resultados están en [memoria-calculo.md](memoria-calculo.md), que se regenera con `build.py`.

## Decisiones tomadas
| Tema | Decisión |
|---|---|
| País y normas | Bolivia. Unidades SI. Tubos ASTM A500 Gr.B (Fy = 317 MPa) y planchas A36 |
| Pantalla | Envolvente de 2200 × 1300 × 150 mm y 150 kg (el valor definitivo sale de la Fase 2) |
| Mástil | Telescópico de 2 tramos (120×120×4 / 100×100×4), con winche manual de 1200 lb y cable de 5 mm |
| Giro | Manual 360°: espiga de 5" dentro de una camisa de 6" con bujes UHMW; disco con 24 agujeros (cada 15°) y pasador Ø16 |
| Taller | Soldadura MIG, corte y plegado CNC. **El eje, la suspensión, las ruedas, el acoplador y los gatos se compran hechos** |
| Acabado | Sin galvanizado en caliente: arenado, primer epóxico rico en zinc y poliuretano RAL 1023 |

## Criterios de verificación
| Criterio | Valor | Por qué |
|---|---|---|
| Peso bruto | ≤ 1000 kg, **con freno de inercia** | El peso real estimado (~890 kg) supera los 750 kg de un remolque liviano sin freno. Ver «Cambios respecto del plan» |
| Carga en la lanza | 7 % a 12 % del peso | Estabilidad en ruta (evita el serpenteo) y que una persona pueda manejar la lanza con la rueda jockey |
| Altura de transporte | ≤ 2600 mm | Paso por portones y garajes, y menos viento en ruta |
| Altura libre de la pantalla | ≥ 2100 mm | Visibilidad sobre los vehículos y los peatones (**por confirmar con el manual de dispositivos de la ABC**) |
| Viento de operación | 80 km/h, FS al vuelco ≥ 1.5 | Solo cuentan los 4 gatos, con densidad del aire a nivel del mar (en el altiplano la presión real es ~30 % menor) |
| Viento extremo | 100 km/h, FS ≥ 1.0 con la pantalla elevada | Por encima de 80 km/h, el procedimiento exige bajar la pantalla y poner el panel en horizontal |
| Tensiones | σ ≤ Fy / 1.67 (ASD) | Largueros y lanza con un factor dinámico de 2.0 (caminos sin pavimentar) |
| Flecha del mástil | ≤ L/100 con 80 km/h | Que la pantalla no vibre de forma visible |
| Pasadores | τ ≤ 0.4·Fy (SAE 1045) | |
| Winche y cable | FS ≥ 1.5 y FS ≥ 5 | Práctica habitual de izaje |

## Cambios respecto del plan inicial
1. **Freno de inercia obligatorio.** El plan apuntaba a ≤ 750 kg. Con la pantalla de 150 kg, el arreglo solar de ~800 W, 100 kg de baterías y estabilizadores de alcance suficiente, el peso llega a ~890 kg. Se adoptan un eje con frenos de tambor y un acoplador de inercia (CO-01 y CO-04). Además, el peso extra mejora la estabilidad al vuelco.
2. **Criterio de viento.** El plan pedía FS ≥ 1.5 a 100 km/h. Cumplirlo con estos ~890 kg obligaría a usar gatos de más de 3.5 m de separación o lastre. Se adopta lo habitual en los VMS comerciales: **FS ≥ 1.5 a 80 km/h en operación** y **FS ≥ 1.0 a 100 km/h**, con la obligación de bajar la pantalla por encima de 80 km/h.
3. **Posición del mástil.** Va en x = 150 mm (delante del eje) para que la camisa de 6" no choque con el tubo del eje. El cajón quedó de 1100 × 550 mm, en sentido transversal, para que la carga en la lanza no pase del 12 %.

## Pendientes por confirmar con fuentes oficiales bolivianas
- Reglamento de tránsito para remolques: freno, luces, placa y peso máximo sin freno.
- Manual de dispositivos de control de tránsito de la ABC: altura y tamaño de las señales temporales y colores admitidos en un VMS.
- NB 1225003 (acciones del viento): velocidades básicas por región.
- Conector eléctrico más común en el parque automotor local (ISO 1724 de 7 pines frente a 4 pines plano).
