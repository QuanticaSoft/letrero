# Fase 2: memoria de cálculo de la pantalla

Generada por `fase2-pantalla/build.py` el 17/12/2026. No editar a mano: los valores salen de `fase2-pantalla/params.py`.

## Matriz

- Paso P20; matriz de 96 x 56 = 5376 píxeles, 21504 LED ámbar (2 cadenas de 2 por píxel; el prototipo monta una).
- 6 x 7 = 42 módulos de 320 x 160 mm (16 x 8 px).
- Área activa de 1920 x 1120 mm en un gabinete de 2200 x 1300 x 150 mm.

## Legibilidad

| Fuente | Líneas x caracteres | Letra (mm) | Trazo (mm) | Lectura FHWA (m) | Lectura estudio danés (m) | Tiempo de lectura (s) a v máx. |
|---|---|---|---|---|---|---|
| urbana | 3 x 8 | 320 | 40 | 154 | 224 | 7.9 a 70 km/h |
| carretera | 2 x 6 | 460 | 60 | 221 | 322 | 7.2 a 110 km/h |

## Brillo y consumo

- Objetivo de 12000 cd/m² tras una ventana que transmite 88%: 5.45 cd por píxel, 1.36 cd por LED, 17.9 mA por LED.
- Píxeles encendidos en el catálogo: 22% de media, 31% como máximo.
- Potencia con todo encendido al 100 %: 1286 W. Por columna: 193 W, 8.9 A en su bus de 24 V.
- Mensaje más cargado del catálogo, a pleno sol: 405 W.

| Período | Horas | Brillo | Potencia media (W) |
|---|---|---|---|
| Día soleado | 6 | 100% | 296 |
| Día nublado o mañana y tarde | 5 | 50% | 152 |
| Crepúsculo | 1 | 15% | 51 |
| Noche | 12 | 4% | 20 |

**Energía diaria: 2820 Wh** (2628 Wh de LED + 192 Wh de control). Es el dato de entrada de la Fase 4.

## Gabinete

- Ventana: presión de 567 Pa a 100 km/h; paño de 312 x 1140 mm entre montantes; tensión de 2.5 MPa y flecha de 5.0 mm (Roark, placa apoyada).
- Espacio libre entre la visera y la ventana: 41.4 mm.

| Componente | kg |
|---|---|
| Módulos LED P20 | 21.0 |
| Chapa trasera de aluminio | 15.4 |
| Laterales de aluminio | 5.7 |
| Rieles de módulos | 6.3 |
| Refuerzos traseros | 4.3 |
| Orejas de fijación | 0.7 |
| Marco de la ventana | 2.2 |
| Montantes de la ventana | 3.1 |
| Policarbonato | 10.6 |
| Distribución de 24 V | 1.0 |
| Controlador | 1.5 |
| Cableado | 4.0 |
| Herrajes y burletes | 4.0 |
| **Total** | **79.7** |

## Verificaciones

| Grupo | Verificación | Valor | Límite | Unidad | Cumple | Nota |
|---|---|---|---|---|---|---|
| Legibilidad | Altura de letra urbana (MUTCD) | 320.00 | 305 | mm | Sí |  |
| Legibilidad | Bloque de 3 líneas urbana entra en la matriz | 54 | 56 | px | Sí |  |
| Legibilidad | Caracteres por línea urbana | 8 | 8 | - | Sí |  |
| Legibilidad | Tiempo de lectura urbana a 70 km/h (FHWA, conservador) | 7.90 | 4.00 | s | Sí |  |
| Legibilidad | Altura de letra carretera (MUTCD) | 460.00 | 457 | mm | Sí |  |
| Legibilidad | Bloque de 2 líneas carretera entra en la matriz | 52 | 56 | px | Sí |  |
| Legibilidad | Caracteres por línea carretera | 6 | 6 | - | Sí |  |
| Legibilidad | Tiempo de lectura carretera a 110 km/h (FHWA, conservador) | 7.23 | 4.00 | s | Sí |  |
| Legibilidad | Distancia de lectura en carretera (FHWA) | 220.94 | 190 | m | Sí | Mínimo regional: manual argentino de obras |
| Brillo y consumo | Corriente por LED para el brillo objetivo | 17.94 | 20 | mA | Sí | Objetivo 12000 cd/m² tras el policarbonato |
| Brillo y consumo | El perfil de brillo suma 24 h | 24.00 | 24 | h | Sí |  |
| Brillo y consumo | Corriente de cada buck de 6 V del módulo (128 canales) | 2.30 | 2.85 | A | Sí | 193 W por columna al 100 % |
| Brillo y consumo | Tensión necesaria de la cadena (2 LED a Vf máx. + driver) | 5.80 | 6.00 | V | Sí |  |
| Gabinete | Tensión del policarbonato (100 km/h) | 2.52 | 20 | MPa | Sí |  |
| Gabinete | Flecha del policarbonato + holgura mínima frente al espacio libre | 15.03 | 41.40 | mm | Sí | Teoría lineal: sobrestima la flecha real |
| Gabinete | Flexión de los montantes | 35.38 | 86.83 | MPa | Sí |  |
| Gabinete | Bordes del gabinete ≥ 60 mm (marco y burlete) | 90.00 | 60 | mm | Sí |  |
| Acople con la chata (Fase 1) | Envolvente igual a la de la Fase 1 | 0 | 0 | mm | Sí | (2200, 1300, 150) |
| Acople con la chata (Fase 1) | Diferencia con el peso de pantalla de fase1-chata/params.py | 1.30 | 5.00 | kg | Sí | Si no cumple, actualizar PANTALLA_KG y regenerar la Fase 1 |
| Acople con la chata (Fase 1) | Pernos de los postes sobre refuerzos | 8 | 8 | - | Sí |  |
| Acople con la chata (Fase 1) | Perno de la viga sobre el techo: lleva oreja | 90.00 | 0 | mm | Sí | Oreja de 190 mm de alto |
| Acople con la chata (Fase 1) | Corte por perno M10 8.8 (viento 100 km/h + peso) | 180.06 | 11113.77 | N | Sí |  |
| Acople con la chata (Fase 1) | Chata con la pantalla de 80 kg: Peso bruto | 817.01 | 1000 | kg | Sí | Con freno de inercia |
| Acople con la chata (Fase 1) | Chata con la pantalla de 80 kg: Freno de inercia cuando el peso pasa de 750 kg | 817.01 | 750 | kg | Sí | Freno incluido |
| Acople con la chata (Fase 1) | Chata con la pantalla de 80 kg: Carga en la lanza (mín.) | 8.69 | 7.00 | % | Sí |  |
| Acople con la chata (Fase 1) | Chata con la pantalla de 80 kg: Carga en la lanza (máx.) | 8.69 | 12.00 | % | Sí |  |
| Acople con la chata (Fase 1) | Chata con la pantalla de 80 kg: Carga en el eje | 746.02 | 1500 | kg | Sí |  |
| Acople con la chata (Fase 1) | Chata con la pantalla de 80 kg: Altura de transporte | 2525.00 | 2600 | mm | Sí |  |
| Acople con la chata (Fase 1) | Chata con la pantalla de 80 kg: Altura libre de la pantalla en operación | 2100 | 2100 | mm | Sí |  |
| Acople con la chata (Fase 1) | Chata con la pantalla de 80 kg: FS al vuelco con 80 km/h | 1.79 | 1.50 | - | Sí | Ángulo crítico: 5° |
| Acople con la chata (Fase 1) | Chata con la pantalla de 80 kg: FS al vuelco con 100 km/h | 1.15 | 1.00 | - | Sí | Por encima de este viento hay que bajar la pantalla |
| Acople con la chata (Fase 1) | Chata con la pantalla de 80 kg: Flexión del mástil exterior en la base (100 km/h) | 92.07 | 189.82 | MPa | Sí |  |
| Acople con la chata (Fase 1) | Chata con la pantalla de 80 kg: Flexión del mástil interior en el solape | 40.90 | 189.82 | MPa | Sí |  |
| Acople con la chata (Fase 1) | Chata con la pantalla de 80 kg: Flexión de la camisa de giro | 45.93 | 189.82 | MPa | Sí |  |
| Acople con la chata (Fase 1) | Chata con la pantalla de 80 kg: Solape del mástil en operación | 500 | 500 | mm | Sí |  |
| Acople con la chata (Fase 1) | Chata con la pantalla de 80 kg: Flecha en la punta (80 km/h) | 12.89 | 28.96 | mm | Sí |  |
| Acople con la chata (Fase 1) | Chata con la pantalla de 80 kg: Corte del pasador de giro | 25.35 | 124.00 | MPa | Sí |  |
| Acople con la chata (Fase 1) | Chata con la pantalla de 80 kg: Corte del pasador de altura (carga dinámica) | 9.75 | 124.00 | MPa | Sí |  |
| Acople con la chata (Fase 1) | Chata con la pantalla de 80 kg: FS del winche | 2.73 | 1.50 | - | Sí |  |
| Acople con la chata (Fase 1) | Chata con la pantalla de 80 kg: FS del cable | 9.51 | 5.00 | - | Sí |  |
| Acople con la chata (Fase 1) | Chata con la pantalla de 80 kg: Flexión de los largueros (factor dinámico 2) | 34.20 | 189.82 | MPa | Sí | x = 604 mm |
| Acople con la chata (Fase 1) | Chata con la pantalla de 80 kg: Flexión de la lanza en A | 27.73 | 189.82 | MPa | Sí | x = 1508 mm |
| Acople con la chata (Fase 1) | Chata con la pantalla de 80 kg: Flexión de los travesaños del mástil (viento extremo) | 140.93 | 189.82 | MPa | Sí |  |
| Acople con la chata (Fase 1) | Chata con la pantalla de 80 kg: Flexión del brazo estabilizador | 153.12 | 189.82 | MPa | Sí |  |
| Acople con la chata (Fase 1) | Chata con la pantalla de 80 kg: Flexión de la camisa del estabilizador | 114.71 | 189.82 | MPa | Sí |  |

Verificaciones que no cumplen: **0**.
