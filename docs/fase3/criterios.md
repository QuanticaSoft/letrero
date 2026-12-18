# Fase 3: criterios de diseño de la electrónica

## Decisiones

| Tema | Decisión |
|---|---|
| Controlador | ESP32-S3-WROOM-1-N16R8 con módem LTE Cat-1 **A7670SA** (bandas de Latinoamérica) y GNSS **u-blox MAX-M10S** aparte. El A7670SA no tiene GNSS; el L76K del plan se cambió por el MAX-M10S porque KiCad trae su símbolo y su huella |
| Fabricación | JLCPCB o PCBWay con montaje SMT y piezas del catálogo LCSC. Los LED, las borneras y los IDC se sueldan a mano (THT) |
| LED | **Cree C5SMF-AJS-CU0V0342**: ovalado de 5 mm, ámbar (λd 584-596 nm), bin U0-V0 (1.52 a 3.0 cd a 20 mA) |
| Píxel | **Se diseña para 4 LED y se montan 2** (decisión del usuario). La PCB lleva 2 cadenas de 2 LED por píxel, cada una en un canal de su driver (grupos A y B). El prototipo monta solo el grupo A: la cadena de datos se cierra con R301 en lugar de R302 |
| Driver | **TLC5926** de 16 canales con corriente constante y detección de LED abierto. Hay uno por fila de 16 píxeles y por grupo, así que son 8 en el prototipo y 16 en el diseño completo. Se diseñó con el TLC5927, pero JLCPCB solo tenía 7 unidades en SSOP-24. El TLC5926 comparte la hoja (SLVS677C), el pinout, la fórmula de corriente y la RθJA; solo pierde la detección de LED en corto |
| Alimentación del módulo | Bus de 24 V por columna. Cada grupo tiene un buck LMR33630 de 24 a 6.0 V y un LDO de 3.3 V para la lógica. A la entrada hay un fusible de 3 A, un TVS SMAJ30A y 47 µF |
| Datos | Una cadena por columna con cable plano IDC 2x5. Cada módulo regenera CLK, LAT y OE con un 74LVC245. FALLA es una línea de colector abierto que se activa con el PG de los buck. El brillo se regula con PWM en OE a 2 kHz y 12 bits |
| Extras | **No se respondió; se tomó por defecto** el antirrobo (acelerómetro, geocerca GNSS, sensores de puerta, sirena y baliza) y la telemetría de energía (INA226 con shunt, RS-485 al MPPT, CAN al BMS). **No** hay radar ni cámara; quedan el puerto de expansión 2x5 y el CAN |
| Sensores | Hay dos OPT3001, uno de frente y otro atrás, en placas satélite con JST-SH: dan el brillo automático y detectan el deslumbramiento. El SHT40 mide la temperatura y la humedad del gabinete |
| Herramientas | SKiDL 3.0 describe los circuitos en Python. Con KiCad 10 se hacen el esquemático, el ERC, la PCB y el DRC. [Freerouting](https://github.com/freerouting/freerouting) 2.6 rutea las PCB. Todo se regenera con `build.py` |
| PCB | Módulo y controlador en **4 capas** (JLC04161H-7628: 1 oz en las capas externas, 0.5 oz en las internas). El módulo lleva GND en In1 y +6V_A en In2, y en el dorso rellenos de +6V_B (F) y GND (B). El controlador mide **160 x 100 mm**, lleva GND en In1 y +3V3 en In2, y todas sus piezas van en la cara F. El sensor es de 2 capas y 30 x 20 mm. Reglas: 0.2 mm de separación, pista de 0.25 mm, vía de 0.6/0.3 mm |
| RF | Las pistas de antena (LTE y GNSS) se calculan para 50 Ω como microstrip sobre GND con IPC-2141: 0.35 mm sobre 0.2104 mm de prepreg con εr 4.4. Los U.FL van al borde, junto al módem y al GNSS, y la antena del ESP32 sobresale del borde izquierdo con su zona libre de cobre |

## Fuentes

| Dato | Fuente |
|---|---|
| Intensidad, Vf, reducción con la temperatura y haz del LED | Cree LED, hoja de datos [CLD-CT1112.002](https://assets.cree-led.com/a/ds/l/CLD-CT1112.pdf) (C5SMF-AJS/AJN) |
| Corriente del TLC5927 (IOUT = 1.26 V x VG / Rext x 15), VO mínimo, RθJA y pines | Texas Instruments, [SLVS677C](https://www.ti.com/lit/ds/symlink/tlc5927.pdf) |
| Buck: VFB, frecuencia, t_on mínimo y corriente | Texas Instruments, [LMR33630](https://www.ti.com/lit/ds/symlink/lmr33630.pdf) |
| Módem: VBAT, pico de 2.8 A, capacidad mínima, PWRKEY, UART de 1.8 V y pines | SIMCom, *A7670 Series Hardware Design V1.00* ([simcom.com](https://www.simcom.com/product/A7670X.html)) |
| Pines, PSRAM octal (GPIO 35-37) y GPIO de arranque del módulo | Espressif, [ESP32-S3-WROOM-1 datasheet](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf) |
| GNSS | u-blox, [MAX-M10S](https://www.u-blox.com/en/product/max-m10-series) |
| Ancho de pista | IPC-2221, capa externa, con ΔT de 20 °C y cobre de 1 oz |
| Impedancia de las pistas de RF | IPC-2141 (microstrip); apilado JLC04161H-7628 de [JLCPCB](https://jlcpcb.com/impedance) |
| Huella del A7670SA (LGA-88, 24 x 24 mm) | SIMCom, *A7670 Series Hardware Design V1.00*, figuras 2-4: 68 pads de 0.6 x 0.8 mm cada 1 mm en el borde, 20 pads de GND de 2.1 mm en una cuadrícula de 3.8 mm y 2 zonas sin cobre. Se genera en `circuitos/huellas.py` |
| GNSS: VIO_SEL, RF_IN y pines libres | u-blox, *MAX-M10S Data sheet* UBX-20035208 R08: VIO_SEL abierto da E/S de 3.3 V; RF_IN trae bloqueo de continua; EXTINT, SDA, SCL, SAFEBOOT_N y RESET_N pueden quedar abiertos (RESET_N tiene pull-up interno) |
| Autorruteo | Freerouting 2.6.0, binario `freerouting-cli` para macOS arm64, descargado de su página de versiones y comprobado contra el SHA-256 publicado |
| Códigos LCSC | Catálogo de [LCSC](https://www.lcsc.com) y [JLCPCB](https://jlcpcb.com/parts). En la BOM, `verificado` significa que el código, el MPN, el encapsulado y la tensión se revisaron en el buscador de JLCPCB (18/12/2026; el stock se vuelve a mirar al pedir). `comprar aparte` marca una pieza sin stock en JLCPCB |

## Resultados principales
Los valores completos están en [memoria-calculo.md](memoria-calculo.md).

| Dato | 2 LED (prototipo) | 4 LED (diseño) |
|---|---|---|
| Luminancia garantizada (Iv mínimo, tras la ventana) | ~6 700 cd/m² | ~12 500 cd/m² |
| Luminancia típica | ~9 300 cd/m² | ~17 300 cd/m² |
| Pantalla al 100 % | 765 W | 1 430 W |
| Corriente por columna a 20 V | 6.4 A | 11.9 A |

- **El prototipo de 2 LED no garantiza el objetivo de 12 000 cd/m²** con el LED del bin más bajo: sirve para validar la electrónica, el firmware y la mecánica. La pantalla para uso en ruta lleva las 4.
- El TLC5926 queda en 113-116 °C de Tj con el gabinete a 60 °C (límite de diseño de 125 °C y 150 °C absoluto). Ese valor usa una RθJA estimada de 80 °C/W, entre la de 1 capa y la de 4 capas, y **hay que medirlo** en el prototipo.

## Verificaciones de KiCad
- Las 3 tarjetas dan **0 errores de ERC**, y su esquemático coincide red por red con la netlist de SKiDL. La comparación la hace `build.py`.
- PCB: el estado del ruteo, el DRC y las conexiones pendientes de cada placa están en la [memoria](memoria-calculo.md#kicad).
- El esquemático se genera con etiquetas de red en lugar de cables, porque el ubicador de SKiDL conectaba mal en los otros modos. Se puede leer, pero no está ordenado como uno hecho a mano.
- **La BOM está completa**: todas las piezas tienen código LCSC revisado. La única excepción es el LED Cree, que JLCPCB no tiene y se compra a un distribuidor (Digi-Key o Mouser) para soldarlo a mano.

### Ruteo automático
Freerouting tarda de 15 a 60 minutos por placa, así que no corre en cada build. `build.py --rutear` rutea las PCB y guarda el `.ses` con la firma SHA-256 del DSN. Un build normal reimporta ese ruteo mientras la colocación y las redes no cambien. Si cambian, la PCB queda "ruteo desactualizado" hasta volver a rutear.

El ruteo automático es un punto de partida y **se revisa a mano en KiCad antes de fabricar**:
- el lazo de entrada y el nodo SW de cada buck;
- las pistas de RF de 50 Ω (RF_LTE_MOD → 0 Ω → RF_LTE → U.FL; RF_GNSS);
- el riel de 3.8 V del módem;
- los retornos de GND de las borneras.
- las 3 conexiones del SHT40 (U6) en el controlador. Su huella trae una zona sin cobre que llega hasta 0.2 mm del extremo de los pads, y Freerouting le aplica la separación de 0.2 mm, así que no puede entrar. En KiCad se completan con 3 tramos cortos que salen hacia afuera de los pads.

Cuando una placa ya se revisó a mano, su nombre se agrega a `PCB_CONGELADAS` en `params.py`. Desde ahí el build deja de regenerarla y solo corre el DRC, así no se pierde el trabajo manual.

## Cambios en la Fase 2 (rev. B)
Ver [criterios de la Fase 2](../fase2/criterios.md#revisión-b-por-la-fase-3). En resumen:
- el bus de 24 V con un buck en cada módulo reemplaza a las 6 fuentes;
- el píxel tiene 4 LED;
- los agujeros del módulo pasan a (±140, ±60) mm y los rieles a C 50x15x2;
- la pantalla pesa 79.7 kg y la chata sigue cumpliendo.

## Pendientes
- **Revisar a mano el ruteo automático** en KiCad (ver arriba) y pedir el apilado JLC04161H-7628 con control de impedancia.
- Riesgo de compra: la página de u-blox marca las variantes del MAX-M10 como "not longer available", aunque JLCPCB tiene el MAX-M10S-00B (C4153167) en stock. Antes de fabricar hay que confirmar el stock o elegir un reemplazo con la huella `ublox_MAX`.
- Pocas unidades en stock: la bobina SRP7028A-150M del módulo (143 u., C1847948) alcanza para una sola pantalla: 42 bobinas con 2 LED y 84 con 4 LED. Hay que verificarla al pedir. La alternativa es la MDA7030-150M (C2847486), que necesita otra huella. Para la Rext de 931 Ω se usa el RTT039310FTP (C103878, 8 300 u.), porque el 0603WAF9310T5E tenía 12.
- Probar el TLC5926 a 60 °C en el prototipo y medir la Tj (por la caída VO, o con termopar en la carcasa).
- Comprar la EN 12966 y verificar el haz y la luminancia con el LED elegido.
- Fase 4: el pico de 72 A (4 LED) dimensiona el cable, el fusible de batería y el BMS.
