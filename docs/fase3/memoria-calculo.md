# Fase 3: memoria de cálculo de la electrónica

Generada por `fase3-electronica/build.py` el 18/12/2026. No editar a mano: los valores salen de `fase3-electronica/params.py` y de la Fase 2.

## LED y drivers

- Intensidad necesaria por píxel: 5.45 cd (Fase 2). Fracción encendida del catálogo de mensajes: media 22%, máxima 31%.
- Corriente máxima del LED a 60 °C según la curva de reducción: 29.2 mA. Tensión de una cadena de 2 LED en frío (-20 °C, Vf máx.): 5.98 V.

| Dato | 2 LED (prototipo) | 4 LED (diseño) |
|---|---|---|
| Cadenas de 2 LED por píxel | 1 | 2 |
| TLC5926 por módulo | 8 | 16 |
| Buck de 6 V por módulo | 1 | 2 |
| Rext (Ω) | 931 | 1000 |
| Corriente por cadena (mA) | 20.1 | 18.8 |
| Luminancia garantizada (cd/m², Iv mín.) | 6736 | 12542 |
| Luminancia típica (cd/m²) | 9306 | 17327 |
| Tensión sobre el driver (V) | 2.00 | 2.00 |
| Potencia por TLC5926 (W) | 0.70 | 0.66 |
| Tj del TLC5926 a 60 °C (°C) | 116 | 113 |
| Tj con la RθJA de 1 capa (°C) | 130 | 126 |
| Tj del LDO (°C) | 97 | 97 |
| Corriente de cada buck (A) | 2.73 | 2.55 |
| Potencia del módulo al 100 % (W) | 18.2 | 34.1 |
| Pantalla completa al 100 % (W) | 765 | 1430 |
| Mensaje más cargado, pleno sol (W) | 236 | 442 |
| Energía de LED por día (Wh) | 1563 | 2923 |

## Alimentación

| Convertidor | V objetivo | Rfb inferior | V real | L (µH) | Isat mín. (A) | Carga (A) |
|---|---|---|---|---|---|---|
| Buck LED del módulo | 6 | 20 k | 6.000 | 15 | 3.14 | 2.73 |
| Buck del módem | 3.8 | 35.7 k | 3.801 | 10 | 3.22 | 2.80 |
| Buck 3.3 V del controlador | 3.3 | 43.2 k | 3.315 | 10 | 1.17 | 0.80 |

| Columna | Módulo (A) | Columna (A) | Cable | Caída (V) | Fusible (A) | Pista (mm) | Batería (A) |
|---|---|---|---|---|---|---|---|
| 2 LED | 0.91 | 6.4 | AWG 14 | 0.26 | 10 | 2.6 | 38 |
| 4 LED | 1.70 | 11.9 | AWG 14 | 0.49 | 15 | 6.1 | 72 |

- Controlador: 0.99 W de media, 13.6 W de pico (0.68 A a 20 V), 24 Wh/día.
- Shunt de 0.5 mΩ: 40 mV a 72 A.

## Datos y pines

- Cadena 2 LED: 896 bits, 0.224 ms por cuadro a 4 MHz (hasta 4464 cuadros/s).
- Cadena 4 LED: 1792 bits, 0.448 ms por cuadro a 4 MHz (hasta 2232 cuadros/s).
- PWM de OE: 2000 Hz con 12 bits (reloj LEDC 8.19 MHz); 164 pasos por debajo del 4 % de brillo nocturno.
- GPIO de arranque usados: [0, 46] (con su nivel por defecto); libres: [3, 45].

## KiCad

| Tarjeta | Piezas | Redes | ERC | Esquemático = netlist |
|---|---|---|---|---|
| modulo | 617 | 581 | sin errores | sí |
| controlador | 169 | 160 | sin errores | sí |
| sensor_luz | 7 | 5 | sin errores | sí |

| PCB | Ruteo | DRC | Conexiones sin rutear |
|---|---|---|---|
| módulo | ruteada (Freerouting, revisar a mano) | sin errores | 0 |
| controlador | ruteada (Freerouting, revisar a mano) | sin errores | 3 |
| sensor de luz | ruteada (Freerouting, revisar a mano) | sin errores | 0 |

## Verificaciones

| Grupo | Verificación | Valor | Límite | Unidad | Cumple | Nota |
|---|---|---|---|---|---|---|
| LED y drivers | Luminancia garantizada con 4 LED por píxel (bin mínimo, 25 °C) | 1.254e+04 | 12000 | cd/m² | Sí | 18.8 mA por cadena; objetivo de la Fase 2 |
| LED y drivers | Tensión de la cadena con Vf máx. en el frío del altiplano | 5.98 | 6 | V | Sí | -20 °C; 2 LED + VO mín. del TLC5926 |
| LED y drivers | [2 LED] Corriente dentro del rango recomendado por Cree | 20.14 | 30 | mA | Sí | Rext = 931 Ω; rango 10-30 mA |
| LED y drivers | [2 LED] Corriente frente al derateo del LED a 60 °C | 20.14 | 29.23 | mA | Sí | fig. 4 de la hoja de Cree |
| LED y drivers | [2 LED] Tensión sobre el driver (VO mín. 0.6 V) | 2 | 0.6 | V | Sí | Vf típico en caliente |
| LED y drivers | [2 LED] Tj del TLC5926 con 16 canales encendidos | 116.3 | 125 | °C | Sí | 0.70 W; 80 °C/W estimado; con la cifra de 1 capa: 130 °C (corta a 150 °C) |
| LED y drivers | [2 LED] Tj del LDO de 3.3 V de cada grupo | 97.42 | 125 | °C | Sí | 0.42 W en SOT-223 |
| LED y drivers | [2 LED] Corriente de cada buck de 6 V | 2.732 | 2.85 | A | Sí | LMR33630ADDAR de 3 A, con 5 % de margen |
| LED y drivers | [4 LED] Corriente dentro del rango recomendado por Cree | 18.75 | 30 | mA | Sí | Rext = 1000 Ω; rango 10-30 mA |
| LED y drivers | [4 LED] Corriente frente al derateo del LED a 60 °C | 18.75 | 29.23 | mA | Sí | fig. 4 de la hoja de Cree |
| LED y drivers | [4 LED] Tensión sobre el driver (VO mín. 0.6 V) | 2 | 0.6 | V | Sí | Vf típico en caliente |
| LED y drivers | [4 LED] Tj del TLC5926 con 16 canales encendidos | 112.8 | 125 | °C | Sí | 0.66 W; 80 °C/W estimado; con la cifra de 1 capa: 126 °C (corta a 150 °C) |
| LED y drivers | [4 LED] Tj del LDO de 3.3 V de cada grupo | 97.42 | 125 | °C | Sí | 0.42 W en SOT-223 |
| LED y drivers | [4 LED] Corriente de cada buck de 6 V | 2.554 | 2.85 | A | Sí | LMR33630ADDAR de 3 A, con 5 % de margen |
| Alimentación | Buck 6 V de los LED: error de la tensión con el divisor E96 | 0 | 0.01 | - | Sí | RFBT 100 kΩ, RFBB 20 kΩ → 6.000 V |
| Alimentación | Buck 6 V de los LED: tiempo de encendido mínimo a 32 V | 468.8 | 68 | ns | Sí | L = 15 µH |
| Alimentación | Buck 6 V de los LED: corriente de carga | 2.732 | 3 | A | Sí | inductor con Isat ≥ 3.1 A |
| Alimentación | Buck 3.8 V del módem: error de la tensión con el divisor E96 | 0.0002949 | 0.01 | - | Sí | RFBT 100 kΩ, RFBB 35.7 kΩ → 3.801 V |
| Alimentación | Buck 3.8 V del módem: tiempo de encendido mínimo a 32 V | 297 | 68 | ns | Sí | L = 10 µH |
| Alimentación | Buck 3.8 V del módem: corriente de carga | 2.8 | 3 | A | Sí | inductor con Isat ≥ 3.2 A |
| Alimentación | Buck 3.3 V de la lógica: error de la tensión con el divisor E96 | 0.004489 | 0.01 | - | Sí | RFBT 100 kΩ, RFBB 43.2 kΩ → 3.315 V |
| Alimentación | Buck 3.3 V de la lógica: tiempo de encendido mínimo a 32 V | 259 | 68 | ns | Sí | L = 10 µH |
| Alimentación | Buck 3.3 V de la lógica: corriente de carga | 0.8 | 3 | A | Sí | inductor con Isat ≥ 1.2 A |
| Alimentación | [2 LED] Caída en el cable de columna AWG 14 | 0.01321 | 0.03 | - | Sí | 6.4 A, 2.5 m ida y vuelta |
| Alimentación | [2 LED] Corriente por la bornera del módulo inferior | 6.375 | 15 | A | Sí | el bus de 24 V pasa de un módulo al de arriba |
| Alimentación | [2 LED] Ancho de pista del puente de 24 V (IPC-2221, 1 oz) | 2.554 | 11 | mm | Sí | ΔT 20 °C |
| Alimentación | [2 LED] Fusible del módulo frente a su corriente | 3 | 1.138 | A | Sí | 0.91 A a 20 V |
| Alimentación | [4 LED] Caída en el cable de columna AWG 14 | 0.0247 | 0.03 | - | Sí | 11.9 A, 2.5 m ida y vuelta |
| Alimentación | [4 LED] Corriente por la bornera del módulo inferior | 11.92 | 15 | A | Sí | el bus de 24 V pasa de un módulo al de arriba |
| Alimentación | [4 LED] Ancho de pista del puente de 24 V (IPC-2221, 1 oz) | 6.054 | 11 | mm | Sí | ΔT 20 °C |
| Alimentación | [4 LED] Fusible del módulo frente a su corriente | 3 | 2.129 | A | Sí | 1.70 A a 20 V |
| Alimentación | Capacidad junto al VBAT del módem | 396 | 300 | µF | Sí | picos de 2.8 A (A7670 Hardware Design, cap. 3.1) |
| Alimentación | Tensión del riel del módem dentro de VBAT | 3.801 | 4.2 | V | Sí | 3.4-4.2 V |
| Alimentación | Corriente de pico del controlador frente a su fusible | 0.6824 | 1.5 | A | Sí | 13.6 W con el módem transmitiendo |
| Alimentación | Tensión máxima en el shunt del INA226 | 0.04 | 0.08192 | V | Sí | 80 A en 0.5 mΩ |
| Alimentación | Rango del shunt frente a la corriente máxima de la batería | 80 | 72.2 | A | Sí | pantalla de 4 LED toda encendida + controlador |
| Alimentación | Tensión máxima del bus frente al VIN máx. del LMR33630 | 32 | 36 | V | Sí |  |
| Alimentación | Impedancia de las pistas de antena (microstrip sobre GND, IPC-2141) | 49.98 | 50 | Ω | Sí | 0.35 mm sobre 0.2104 mm de prepreg; ±10 % |
| Alimentación | Ancho de pista del riel de 3.8 V del módem (IPC-2221) | 0.8209 | 1.5 | mm | Sí | 2.8 A de pico, ΔT 20 °C |
| Datos y pines | [2 LED] Cuadros por segundo que admite la cadena a 4 MHz | 4464 | 100 | Hz | Sí | 896 bits por columna, 0.22 ms |
| Datos y pines | [4 LED] Cuadros por segundo que admite la cadena a 4 MHz | 2232 | 100 | Hz | Sí | 1792 bits por columna, 0.45 ms |
| Datos y pines | GPIO asignados dos veces | 0 | 0 | - | Sí |  |
| Datos y pines | GPIO que el WROOM-1 no expone | 0 | 0 | - | Sí |  |
| Datos y pines | GPIO usados por la PSRAM octal | 0 | 0 | - | Sí |  |
| Datos y pines | Pines de strapping usados solo para BOOT y el LED (estados seguros al arrancar) | 2 | 2 | - | Sí | [0, 46] |
| Datos y pines | Direcciones I2C repetidas | 0 | 0 | - | Sí |  |
| Datos y pines | Reloj del PWM de OE frente al temporizador LEDC | 8192000 | 8e+07 | Hz | Sí | 2000 Hz x 12 bits |
| Datos y pines | Pasos de PWM en el brillo nocturno | 163.8 | 100 | - | Sí | atenuación suave sin escalones visibles |

Verificaciones que no cumplen: **0**.
