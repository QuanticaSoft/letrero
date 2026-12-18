# Revisión comparativa: VMS de TEC Industrial ↔ Letrero VMS solar

**Para:** TEC Industrial, para revisión y comentarios · **Fecha:** 18 de diciembre de 2026 · **Estado:** borrador para discusión

Este documento compara el paquete «VMS» de TEC Industrial (rev. C, 15 a 18 de diciembre de 2026) con el proyecto Letrero VMS solar (Fases 1 a 3). Enumera las coincidencias, las diferencias y lo que habría que decidir para desarrollar un diseño común. Las cifras salen de los archivos de cada parte; lo que figura como «por comprobar» todavía no está verificado.

## 1. Igualdades

| Tema | TEC (paquete VMS) | Letrero VMS solar |
|---|---|---|
| Producto | Tablero VMS solar móvil sobre remolque, con mástil | Letrero VMS solar sobre chata remolcable, con mástil telescópico |
| Color | LED ámbar de 590 nm (HLMP-EL30-PS000) | LED ámbar de 590 nm (Cree C5SMF-AJS) |
| LED | THT de 5 mm, 4 LED por punto | THT de 5 mm, racimo de 4 por píxel (prototipo con 2 montados) |
| Driver | TI de corriente constante con registro serie (TLC59282: SIN, SCLK, LAT, BLANK) | TI TLC5926, de la misma familia de interfaz serie |
| Microcontrolador | ESP32-S3 | ESP32-S3-WROOM-1-N16R8 |
| Batería | Banco nominal de 24 V | LiFePO4 8S de 25,6 V nominales |
| Sensor de luz | En la parte alta, mirando al ambiente | OPT3001 detrás de la ventana frontal |
| Formato urbano | 3 líneas × 8 caracteres | 3 líneas × 8 caracteres (fuente urbana) |
| Herramientas | KiCad 10 (10.0.8), Gerber y CAM, Python para verificar | KiCad 10.0.9, SKiDL y Python |
| Metodología | Verificación por script contra la netlist, ERC y DRC en 0, ensayos de banco | Pruebas automáticas, ERC y DRC, memorias de cálculo |
| Pendientes reconocidos | Estanqueidad, cálculo estructural, energía y software | Energía (Fase 4) y software (Fase 5) |

## 2. Diferencias (de mayor a menor impacto)

### 2.1 Resolución y paso
- **TEC:** 48 × 28 = 1.344 puntos a P45 (24 placas M01 de 8 × 7 puntos).
- **Letrero:** 96 × 56 = 5.376 píxeles a P20 (42 módulos de 16 × 8).
- **Consecuencia:** TEC tiene 4 veces menos puntos. Por coincidencia, TEC monta 5.376 LED. El Letrero tiene 10.752 en el prototipo de 2 LED por píxel y 21.504 en la versión de 4.

### 2.2 Legibilidad y norma
- **TEC:** Fuente de 5 × 7 con unos 291 mm de altura luminosa.
- **Letrero:** Letra de 305 mm o más en vía urbana y de 457 mm o más en carretera (MUTCD, a falta de norma boliviana para VMS).
- **Consecuencia:** Los 291 mm no alcanzan el mínimo urbano adoptado. Con 28 filas no caben la fuente de carretera de 2 líneas × 6 caracteres ni pictogramas detallados.

### 2.3 Gabinete y marco
- **TEC:** 2.317 × 1.415 × 100 mm. Tubo galvanizado de 100 × 50 × 1,5, angular de 37 × 37 × 2 y travesaños T2 a T4.
- **Letrero:** 2.200 × 1.300 × 150 mm. Aluminio 5052 de 2 mm con rieles C 50 × 15 × 2, IP65 y frente de policarbonato. Pantalla de unos 81 kg.
- **Consecuencia:** El frente de TEC tiene un 15 % más de área (3,28 m² frente a 2,86 m²) y no entra en la envolvente que fijó el diseño de la chata. Hay que recalcular viento, vuelco, altura y peso.

### 2.4 Térmica y estanqueidad
- **TEC:** Tapa posterior con entrada inferior y salida superior de aire, y ventilación forzada si hace falta.
- **Letrero:** Gabinete cerrado IP65, diseñado para 60 °C interiores como máximo.
- **Consecuencia:** Los dos enfoques no son compatibles: hay que elegir uno y validarlo con ensayo al sol y de polvo y agua.

### 2.5 Alimentación del módulo
- **TEC:** 10 V regulados para LED y 3,3 V para lógica, que llegan por J3 desde abajo. La placa no admite 24 V.
- **Letrero:** Bus de 24 V por columna, con un buck LMR33630 (24 a 6 V) y un LDO de 3,3 V en cada módulo.
- **Consecuencia:** La conversión de TEC es central y la del Letrero está distribuida. Esto cambia el cableado, la caída de tensión en el mástil y la protección.

### 2.6 Barrido
- **TEC:** Multiplexado 1/2: bancos A y B conmutados con PMOS AO3401A y NPN MMBT3904. 28 salidas atienden 56 puntos.
- **Letrero:** Manejo estático: un canal del driver por cadena y atenuación global por PWM en OE a 2 kHz.
- **Consecuencia:** El ciclo útil del 50 % reduce a la mitad el brillo medio de cada LED.

### 2.7 Potencia y energía
- **TEC:** Unos 113 W con todos los puntos encendidos. Referencia de 500 Wp de panel y 1.000 Wh de batería, por comprobar.
- **Letrero:** 765 W al 100 % (prototipo de 2 LED), 236 W en el mensaje más cargado a pleno sol. Previstos 2 paneles de unos 400 W y unos 10 kWh de batería para 5 días de autonomía.
- **Consecuencia:** Ninguno de los dos balances está cerrado todavía, pero difieren en un orden de magnitud.

### 2.8 Brillo
- **TEC:** El paquete no trae cálculo de luminancia.
- **Letrero:** Objetivo de 12.000 cd/m² en eje, calculado con la intensidad mínima garantizada del LED.
- **Consecuencia:** Hay que comprobar si P45 con 4 LED y 50 % de ciclo útil llega al objetivo. Falta confirmar el bin de intensidad del HLMP-EL30-PS000.

### 2.9 Cadenas de datos
- **TEC:** 4 cadenas horizontales de 6 placas. Conectores de 2,54 mm y 7 pines: DIN, SCLK, LAT, BLANK, EN_A, EN_B y GND.
- **Letrero:** 6 cadenas verticales de 7 módulos. IDC de 2 × 5 con CLK, DAT, LAT, OE y FALLA, y buffer 74LVC245 en cada módulo.
- **Consecuencia:** Los conectores y los protocolos no son intercambiables.

### 2.10 Ubicación del controlador
- **TEC:** En un recinto inferior junto a las baterías. El enlace diferencial que sube por el mástil está pendiente de diseño.
- **Letrero:** En el borde izquierdo dentro del gabinete de la pantalla, con la caja de fusibles de 24 V debajo.
- **Consecuencia:** Hay que decidir dónde va. Si va abajo, falta el enlace del mástil (receptores, cable y longitud extendida).

### 2.11 Conectividad y funciones extra
- **TEC:** No se mencionan.
- **Letrero:** Módem 4G A7670SA, GNSS MAX-M10S, acelerómetro antirrobo, telemetría de batería (INA226), humedad y temperatura (SHT40) y contactos de puerta.
- **Consecuencia:** Habría que incorporar estas funciones al diseño de TEC o descartarlas de forma explícita.

### 2.12 PCB del módulo
- **TEC:** 360 × 315 mm, 2 capas, FR-4. 19 piezas SMD en el reverso y montaje a mano.
- **Letrero:** 320 × 160 mm, 4 capas. Montaje SMT en JLCPCB con piezas LCSC.
- **Consecuencia:** La placa grande tiene menos piezas por punto, pero cuesta más fabricarla, enviarla y reponerla en campo.

### 2.13 Fijación de los módulos
- **TEC:** 144 centros, de los cuales 12 fijaciones laterales siguen sin resolver: quedarían 1,4 mm de acero hasta el borde. Rebajes de 16 × 30 mm para J1 y J2.
- **Letrero:** 4 agujeros M4 por módulo a (±140, ±60) mm sobre los rieles C.
- **Consecuencia:** Hay que resolver las 12 fijaciones de TEC antes de cortar el marco.

### 2.14 Software
- **TEC:** Banco.ino (una placa, se apaga a los 30 s), mapa.py (imagen de 48 × 28 a tramas de 24 bytes) y una nota sobre texto en movimiento.
- **Letrero:** Software previsto para la Fase 5. Fuentes y pictogramas ya exportados en JSON.
- **Consecuencia:** El MUTCD (capítulo 2L) no admite texto desplazable ni animación en señales de mensaje variable. Hay que confirmar la norma aplicable antes de implementarlo.

### 2.15 Documentación
- **TEC:** Sigla «VMA». Rev. C. Planos y tablas en PDF y XLSX.
- **Letrero:** Sigla «VMS». Rev. B. Planos, BOM y KiCad generados de forma paramétrica desde un único archivo de parámetros por fase.
- **Consecuencia:** Conviene unificar la nomenclatura y las revisiones.

## 3. Observaciones sobre el paquete de TEC

- Ensayos.xlsx: las 10 pruebas (huellas, continuidad, 3V3, VIN, corriente de pico, tiempo muerto, puntos 1 a 56, temperatura de U1/U2, lectura a distancia y consumo diario) siguen pendientes.
- Materiales.xlsx no tiene precios cargados (columnas en Bs vacías).
- ERC y DRC en 0, pero con verificaciones excluidas (huellas sin courtyard y filtros de huella). Conviene revisarlas.
- U2 usa solo 12 de sus 16 salidas (28 ramas en total). Quedan 4 canales libres.
- La documentación es coherente: 224 LED por placa, 56 ramas verificadas contra la netlist y 144 centros (96 + 30 + 6 + 12).
- Faltan por diseñar los conectores laterales de recambio rápido, el control integral y el desplazamiento de texto.

## 4. Decisiones a acordar

| # | Decisión | Comentario de TEC |
|---|---|---|
| 1 | Paso y resolución: P20 (96 × 56) o P45 (48 × 28) | |
| 2 | Altura mínima de letra y norma de referencia (MUTCD u otra) | |
| 3 | Envolvente y material del gabinete (aluminio 2.200 × 1.300 × 150 o acero 2.317 × 1.415 × 100) | |
| 4 | Gabinete IP65 cerrado o con ventilación | |
| 5 | Alimentación: 24 V con conversión en cada módulo o 10 V y 3,3 V centrales | |
| 6 | Barrido estático o multiplexado 1/2 | |
| 7 | Ubicación del controlador y enlace por el mástil | |
| 8 | Conector y cadenas de datos (columnas o filas) | |
| 9 | Presupuesto de energía: paneles, batería y autonomía de 5 días | |
| 10 | Conectividad 4G, GNSS, antirrobo y telemetría | |
| 11 | Texto en movimiento: ¿se permite? | |

## Fuentes revisadas

- **Paquete de TEC:** 00_LEER_PRIMERO.txt; 01_Marco (G05F.pdf, G05F.dxf, G05F_Centros.csv, Disipacion_termica.txt); 02_Electronica (04_Electronica_A3.pdf, Materiales_y_banco.pdf, M01_Detalle_U1.pdf, proyecto KiCad M01, CAM, Materiales.xlsx, Ensayos.xlsx, Ramas.csv, Posiciones.csv, SMT.csv, ERC.txt, DRC.txt, mapa.py, Verificar.py, Banco.ino); 03_Control (Distribucion.pdf, Texto_en_movimiento.txt); 04_Muestras.
- **Letrero VMS solar:** Requisitos del producto; Fase 1 (chata rev. B); Fase 2 (pantalla P20 rev. B: parámetros, criterios y memoria de cálculo); Fase 3 (electrónica: parámetros, criterios y memoria de cálculo).
