# Resumen de `VMS/`: tablero VMS solar de TEC Industrial

Paquete técnico de un **prototipo** de letrero LED ámbar de mensaje variable para remolque, con fecha 18/12/2026: 55 archivos, 6,4 MB. Contiene el marco mecánico (G-05F) y la placa LED (M01 rev. B). La placa está diseñada, pero no hay ningún ensayo registrado. El control completo, la energía y el cálculo estructural siguen pendientes. Los propios documentos piden no usarlo en carretera todavía.

La comparación con el diseño P20 de este repositorio está en [comparacion-VMS-TEC.md](comparacion-VMS-TEC.md).

## Datos principales

| Aspecto | Valor |
|---|---|
| Marco exterior | 2.317 × 1.415 × 100 mm, tubo galvanizado 100 × 50 × 1,5 |
| Módulos | 24 placas M01 de 360 × 315 mm (6 columnas × 4 filas) |
| Resolución | 48 × 28 = 1.344 puntos, paso de 45 mm |
| LED | 5.376 ámbar de 590 nm, 4 en serie por punto |
| Texto | 3 líneas × 8 caracteres de 5 × 7, unos 291 mm de alto |
| Consumo de los LED | 0,47 A por placa a 10 V; unos 113 W con todo encendido (estimado) |
| Energía de referencia | Panel de 500 Wp, batería de 1.000 Wh, banco de 24 V (por comprobar) |

## Contenido por carpeta

### `01_Marco`
- **Estructura:** un angular de 37 × 37 × 2 mm da 11 mm de apoyo a las placas, con tres travesaños (T2 a T4).
- **Fijaciones:** son 144 centros: 96 en travesaños, 30 en angulares, 6 en pestañas y **12 laterales sin resolver**.
- **Adaptaciones:** ocho rebajes de 16 × 30 mm para los conectores y seis pestañas inferiores.
- **Térmica:** propone una tapa clara con ventilación, bajar el brillo entre 60 y 70 °C y activar la protección por encima de 70 °C. Es una hipótesis para ensayar.

### `02_Electronica`
- **Circuito M01:** dos drivers TLC59282 manejan 56 puntos con 28 salidas, alternando dos bancos (A y B) con MOSFET.
- **PCB:** FR-4 de 2 capas, con 19 componentes SMD en el reverso.
- **Conexiones:** J1 y J2 llevan datos; J3 recibe 10 V y 3,3 V. **Nunca se deben conectar 24 V a J3.**
- **Archivos:** proyecto KiCad, Gerber, taladros, materiales y posiciones.
- **`Banco.ino`:** prueba una sola placa con un ESP32-S3 y se apaga a los 30 s.
- **`mapa.py`:** convierte una imagen de 48 × 28 en tramas de datos.

### `03_Control`
- **Arquitectura:** cuatro cadenas de seis placas, con el ESP32-S3 abajo, en un recinto separado de las baterías, y el sensor de luz arriba.
- **Pendiente:** el enlace diferencial por el mástil y el texto en movimiento, que es solo una propuesta.

### `04_Muestras`
- Una letra «Z» para imprimir a tamaño real en A2 o en cuatro A4, más una vista a escala 1:2.

## Manejo de los LED: registros de desplazamiento con barrido 1/2

La placa M01 usa **registros de desplazamiento** con un multiplexado mínimo de 2 bancos. No es una matriz clásica de filas y columnas.

- **Driver:** cada placa tiene dos TLC59282, registros de desplazamiento de 16 bits con latch y salidas de corriente constante. Hacen de registro y de driver de LED a la vez.
- **Datos:** entran en serie (DATA, SCLK, LAT, BLANK) y pasan de una placa a la siguiente. Hay 4 cadenas de 6 placas, con 192 bits por cadena y por banco.
- **Bancos:** los 56 puntos de la placa comparten 28 salidas. El banco A cubre las columnas 1 a 4 y el banco B, las columnas 5 a 8.
- **Conmutación:** dos MOSFET AO3401A alimentan un banco por vez, lo bastante rápido para que el ojo vea los dos encendidos.

El letrero completo es una «matriz» de 48 × 28 puntos solo en el sentido de la imagen, no del cableado eléctrico.

| | Matriz clásica | TEC (M01) | Diseño P20 de este repositorio |
|---|---|---|---|
| Driver | Filas y columnas | TLC59282 | TLC5926 |
| Barrido | 1/8, 1/16, etc. | 1/2 | Estático, sin barrido |
| Tiempo encendido de cada LED | 12,5 % o menos | Hasta 50 % | Hasta 100 % |
| Cantidad de drivers | Baja | Media | Alta |

Para leer el letrero a pleno sol conviene poco barrido o ninguno: a igual corriente de pico, el barrido 1/2 da la mitad del brillo medio que un manejo estático. A cambio, necesita la mitad de salidas de driver por placa.

## Comprobaciones realizadas
- `mapa.py` pasa su prueba: 1.344 posiciones distintas.
- `Verificar.py`, ejecutado sobre una copia, confirma las 56 ramas y reproduce `Ramas.csv`.
- Las cantidades de componentes y el reparto de los 144 centros coinciden entre archivos.
- Los informes ERC y DRC incluidos dan 0 errores, con algunas comprobaciones desactivadas. No se volvieron a ejecutar.

## Pendientes y riesgos
1. **No perforar los 12 centros laterales:** quedarían solo 1,4 mm de acero hasta el borde.
2. **Ensayos:** las 10 pruebas de `Ensayos.xlsx` figuran como «Pendiente».
3. **Costo:** `Materiales.xlsx` no tiene precios.
4. **Diseño sin terminar:** control integral, enlace del mástil, conectores de recambio rápido, anclaje y cálculo estructural.
5. **Validación:** estanqueidad, temperatura, seguridad eléctrica y lectura en campo.

## Observaciones de la revisión
Estas observaciones no figuran en el paquete de TEC.

- **Autonomía corta:** 1.000 Wh entre 113 W da unas 9 h con todo encendido, sin contar pérdidas. Un mensaje normal consume menos.
- **Margen de tensión:** cuatro LED en serie a 10 V dejan unos 2,5 V por LED, menos las caídas del driver y del MOSFET. Conviene comprobarlo con la tensión máxima del LED.
- **Prueba de banco:** `Banco.ino` enciende cada LED cerca del 7,5 % del tiempo. No sirve para medir los 0,47 A ni la temperatura a plena carga.
- **Brillo:** el paquete no incluye cálculo de luminancia, un dato clave para leerlo a pleno sol.
- **Revisiones mezcladas:** conviven marco G-05F, placa rev. B y planos rev. C.
