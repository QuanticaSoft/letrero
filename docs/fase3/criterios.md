# Fase 3: criterios de diseño de la electrónica

## Decisiones

| Tema | Decisión |
|---|---|
| Controlador | ESP32-S3-WROOM-1-N16R8 con módem LTE Cat-1 **A7670SA** (bandas de Latinoamérica) y GNSS **u-blox MAX-M10S** aparte. El A7670SA no tiene GNSS; el L76K del plan se cambió por el MAX-M10S porque KiCad trae su símbolo y su huella |
| Fabricación | JLCPCB o PCBWay con montaje SMT y piezas del catálogo LCSC. Los LED, las borneras y los IDC se sueldan a mano (THT) |
| LED | **Cree C5SMF-AJS-CU0V0342**: ovalado de 5 mm, ámbar (λd 584-596 nm), bin U0-V0 (1.52 a 3.0 cd a 20 mA) |
| Píxel | **Se diseña para 4 LED y se montan 2** (decisión del usuario). La PCB lleva 2 cadenas de 2 LED por píxel, cada una en un canal de su driver (grupos A y B). El prototipo monta solo el grupo A: la cadena de datos se cierra con R301 en lugar de R302 |
| Driver | TLC5927 de 16 canales con corriente constante y detección de LED abierto o en corto. Hay uno por fila de 16 píxeles y por grupo, así que son 8 en el prototipo y 16 en el diseño completo |
| Alimentación del módulo | Bus de 24 V por columna. Cada grupo tiene un buck LMR33630 de 24 a 6.0 V y un LDO de 3.3 V para la lógica. A la entrada hay un fusible de 3 A, un TVS SMAJ30A y 47 µF |
| Datos | Una cadena por columna con cable plano IDC 2x5. Cada módulo regenera CLK, LAT y OE con un 74LVC245. FALLA es una línea de colector abierto que se activa con el PG de los buck. El brillo se regula con PWM en OE a 2 kHz y 12 bits |
| Extras | **No se respondió; se tomó por defecto** el antirrobo (acelerómetro, geocerca GNSS, sensores de puerta, sirena y baliza) y la telemetría de energía (INA226 con shunt, RS-485 al MPPT, CAN al BMS). **No** hay radar ni cámara; quedan el puerto de expansión 2x5 y el CAN |
| Sensores | Hay dos OPT3001, uno de frente y otro atrás, en placas satélite con JST-SH: dan el brillo automático y detectan el deslumbramiento. El SHT40 mide la temperatura y la humedad del gabinete |
| Herramientas | SKiDL 3.0 describe los circuitos en Python. Con KiCad 10 se hacen el esquemático, el ERC, la PCB y el DRC. Todo se regenera con `build.py` |

## Fuentes

| Dato | Fuente |
|---|---|
| Intensidad, Vf, reducción con la temperatura y haz del LED | Cree LED, hoja de datos [CLD-CT1112.002](https://assets.cree-led.com/a/ds/l/CLD-CT1112.pdf) (C5SMF-AJS/AJN) |
| Corriente del TLC5927 (IOUT = 1.26 V x VG / Rext x 15), VO mínimo, RθJA y pines | Texas Instruments, [SLVS677C](https://www.ti.com/lit/ds/symlink/tlc5927.pdf) |
| Buck: VFB, frecuencia, t_on mínimo y corriente | Texas Instruments, [LMR33630](https://www.ti.com/lit/ds/symlink/lmr33630.pdf) |
| Módem: VBAT, pico de 2.8 A, capacidad mínima, PWRKEY, UART de 1.8 V y pines | SIMCom, *A7670 Series Hardware Design V1.00* ([simcom.com](https://www.simcom.com/product/A7670X.html)) |
| Pines, PSRAM octal (GPIO 35-37) y GPIO de arranque del módulo | Espressif, [ESP32-S3-WROOM-1 datasheet](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf) |
| GNSS | u-blox, [MAX-M10S](https://www.u-blox.com/en/product/max-m10-series) |
| Ancho de pista | IPC-2221, capa externa, con ΔT de 10 °C |
| Códigos LCSC | Catálogo de [LCSC](https://www.lcsc.com) y [JLCPCB](https://jlcpcb.com/parts). En la BOM, `verificado` significa que el código y el MPN se revisaron en la ficha; `confirmar` es una pieza básica muy usada cuyo código hay que confirmar al pedir; `elegir` es un genérico que se elige al cargar la BOM |

## Resultados principales
Los valores completos están en [memoria-calculo.md](memoria-calculo.md).

| Dato | 2 LED (prototipo) | 4 LED (diseño) |
|---|---|---|
| Luminancia garantizada (Iv mínimo, tras la ventana) | ~6 700 cd/m² | ~12 500 cd/m² |
| Luminancia típica | ~9 300 cd/m² | ~17 300 cd/m² |
| Pantalla al 100 % | 765 W | 1 430 W |
| Corriente por columna a 20 V | 6.4 A | 11.9 A |

- **El prototipo de 2 LED no garantiza el objetivo de 12 000 cd/m²** con el LED del bin más bajo: sirve para validar la electrónica, el firmware y la mecánica. La pantalla para uso en ruta lleva las 4.
- El TLC5927 queda en 113-116 °C de Tj con el gabinete a 60 °C (límite de diseño de 125 °C y 150 °C absoluto). Ese valor usa una RθJA estimada de 80 °C/W, entre la de 1 capa y la de 4 capas, y **hay que medirlo** en el prototipo.

## Verificaciones de KiCad
- Las 3 tarjetas dan **0 errores de ERC**, y su esquemático coincide red por red con la netlist de SKiDL. La comparación la hace `build.py`.
- La PCB del módulo tiene 617 piezas colocadas. Los LED van al frente; los drivers, los buck y los conectores, al dorso. El DRC da **0 errores**; quedan 499 conexiones por rutear.
- El esquemático se genera con etiquetas de red en lugar de cables, porque el ubicador de SKiDL conectaba mal en los otros modos. Se puede leer, pero no está ordenado como uno hecho a mano.

## Cambios en la Fase 2 (rev. B)
Ver [criterios de la Fase 2](../fase2/criterios.md#revisión-b-por-la-fase-3). En resumen:
- el bus de 24 V con un buck en cada módulo reemplaza a las 6 fuentes;
- el píxel tiene 4 LED;
- los agujeros del módulo pasan a (±140, ±60) mm y los rieles a C 50x15x2;
- la pantalla pesa 79.7 kg y la chata sigue cumpliendo.

## Pendientes
- **Rutear** la PCB del módulo (4 capas recomendado, cobre de 2 oz en las externas para el bus de 24 V) y diseñar la PCB del controlador y la del sensor.
- **Crear la huella del A7670SA** (LGA-88 de 24 x 24 mm) en `letrero.pretty` a partir del dibujo de SIMCom. La BOM la nombra, pero todavía no existe.
- Revisar en la hoja del MAX-M10S el nivel de VIO_SEL y la alimentación de la antena activa (V_ANT) antes de rutear.
- Las piezas en estado `elegir` y `confirmar` de las BOM (pasivos, conectores, MOSFET de 60 V, portaSIM, U.FL y USB-C) se eligen al cargar la BOM en JLCPCB.
- Probar el TLC5927 a 60 °C en el prototipo y medir la Tj (por la caída VO, o con termopar en la carcasa).
- Comprar la EN 12966 y verificar el haz y la luminancia con el LED elegido.
- Fase 4: el pico de 72 A (4 LED) dimensiona el cable, el fusible de batería y el BMS.
