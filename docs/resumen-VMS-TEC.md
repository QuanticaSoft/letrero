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

## Modularidad y letras grandes

El diseño es modular: el letrero puede crecer agregando placas, y una letra puede repartirse entre varias.

### Crecer por módulos
Cada placa suma 8 × 7 puntos (361 × 316 mm con la junta):
- **A lo ancho:** se agregan placas al final de cada cadena, de J2 a J1. Cada una suma 32 bits por banco.
- **A lo alto:** se agrega otra fila, que necesita su propia cadena y otra salida de datos del controlador.

| Placas | Puntos | Tamaño aprox. sin marco | LED al máximo (estimado) |
|---|---|---|---|
| 6 × 4 (actual) | 48 × 28 | 2,17 × 1,26 m | 113 W |
| 8 × 4 | 64 × 28 | 2,89 × 1,26 m | 150 W |
| 6 × 6 | 48 × 42 | 2,17 × 1,90 m | 169 W |

Lo que limita el crecimiento:
- **Marco:** es de medida fija, así que hay que rediseñarlo y recalcular viento, vuelco y peso en el remolque.
- **Señales:** SCLK, LAT y BLANK atraviesan las placas sin amplificarse. Para cadenas más largas conviene agregar buffers y ensayarlas.
- **Energía:** crecen las fuentes, los cables, la batería y el panel.
- **Software:** `mapa.py` está fijo en 48 × 28 y habría que parametrizarlo.
- **Fallas:** si una placa corta los datos, pueden fallar también las siguientes de su cadena.

### Letras repartidas entre módulos
El programa dibuja sobre un solo lienzo de 48 × 28, y `mapa.py` calcula qué placa enciende cada punto. Los bordes entre placas no limitan el dibujo.

| Letra (puntos) | Altura luminosa | Capacidad |
|---|---|---|
| 5 × 7 | 0,29 m | 3 líneas × 8 caracteres |
| 10 × 14 | 0,61 m | 2 líneas × 4 caracteres |
| 20 × 28 | 1,24 m | 1 línea × 2 caracteres |

- Las letras de 14 filas ocupan dos placas de alto, y las de 28, las cuatro. También entran flechas y símbolos simples.
- La junta casi no se nota: entre placas el paso es de 46 mm en lugar de 45 mm. Una diferencia de brillo o de tono sí se notaría, por eso conviene usar LED del mismo lote.
- El diseño P20 de este repositorio (96 × 56) da bordes más suaves en letras grandes y pictogramas, porque tiene cuatro veces más puntos en un área parecida.

## Cantidad de LED

El letrero actual de TEC necesita **5.376 LED**: 24 placas × 56 puntos × 4 LED por punto. Cada placa lleva 224.

| Placas | Puntos | LED | Con 5 % de repuesto |
|---|---|---|---|
| 1 (prueba) | 56 | 224 | 236 |
| 6 × 4 (actual) | 1.344 | **5.376** | 5.645 |
| 8 × 4 | 1.792 | 7.168 | 7.527 |
| 6 × 6 | 2.016 | 8.064 | 8.468 |

El 5 % de repuesto es una sugerencia de esta revisión; la lista de materiales de TEC no incluye repuestos.

Las letras grandes no necesitan LED adicionales: usan los que ya están montados y solo cambia cuántos se encienden. Ejemplo con una «Z»:

| Tamaño de la Z | LED encendidos |
|---|---|
| 5 × 7 | 60 |
| 10 × 14 | 240 |
| 20 × 28 | 960 |

El diseño P20 de este repositorio tiene 5.376 píxeles (42 módulos de 128) y necesita más LED: 10.752 en el prototipo de 2 LED por píxel y 21.504 en la versión de 4. El número 5.376 coincide por casualidad: en TEC son LED y en el P20 son píxeles.

Conviene comprar primero los 224 de una placa, probarla y después pedir el resto en un solo lote, para que el brillo y el tono sean parejos.

## Qué va en la placa M01 y qué va aparte

### En la misma placa M01
La placa (360 × 315 mm, 2 capas) lleva todo lo necesario para encender sus LED:
- **Frente:** los 224 LED. Son pasantes: se insertan por delante y se sueldan por detrás.
- **Reverso:** los dos TLC59282, los MOSFET y transistores que alternan los bancos, el fusible, las resistencias, los capacitores y los conectores J1, J2 y J3.

La M01 no tiene microcontrolador: solo recibe datos y enciende los puntos que le indican.

**Frente**

![Frente de la placa M01: 224 LED en 56 grupos de 4](../M01_top.png)

**Reverso** (visto desde atrás: J1 queda a la derecha y J2 a la izquierda)

![Reverso de la placa M01: drivers, transistores, conectores y soldaduras de los LED](../M01_bottom.png)

Vistas 3D generadas con KiCad a partir del diseño de TEC; no son fotos. Los colores no son reales: los LED son ámbar y TEC pide frente negro mate.

### Aparte
- **Control:** un solo ESP32-S3 maneja las 24 placas; no hay un controlador por módulo. Va abajo, en una caja separada de las baterías, y se encarga de los mensajes, el barrido y el brillo.
- **Alimentación:** la conversión de los 24 V del banco a 10 V para los LED y 3,3 V para la lógica.
- **Sensor de luz:** arriba, en el letrero.
- **Receptores de señal:** en el letrero, para el cable largo que sube por el mástil.

```
 ABAJO                                 LETRERO
 ESP32-S3 ── datos ──► receptores ──► 4 cadenas de 6 placas M01
 24 V ──► conversión ── 10 V / 3,3 V ──► J3 de cada placa
```

En el paquete de TEC solo la M01 está diseñada. La placa del controlador, la conversión de energía y los receptores del mástil todavía son una propuesta.

### Diferencias con el diseño P20 de este repositorio
El P20 también lleva los LED y los drivers en la misma placa, pero:
- Cada módulo recibe 24 V y tiene su propio convertidor.
- El controlador va dentro del gabinete de la pantalla, y su PCB ya está ruteada, aunque falta revisarla.

## Comprobaciones realizadas
- `mapa.py` pasa su prueba: 1.344 posiciones distintas.
- `Verificar.py`, ejecutado sobre una copia, confirma las 56 ramas y reproduce `Ramas.csv`.
- Las cantidades de componentes y el reparto de los 144 centros coinciden entre archivos.
- Los informes ERC y DRC incluidos dan 0 errores, con algunas comprobaciones desactivadas. No se volvieron a ejecutar.

## Estado de prueba de la placa M01

**No hay ninguna prueba física registrada en el paquete.** Las 10 pruebas de `Ensayos.xlsx` figuran como «Pendiente», sin valores, fecha ni responsable, y no hay fotos ni mediciones de una placa armada. TEC podría haberla probado después del 18/12/2026: conviene preguntarles.

| Tipo de control | Estado |
|---|---|
| Reglas eléctricas y de diseño (ERC y DRC) | 0 errores según los informes de TEC, con algunas comprobaciones desactivadas |
| Conexión de los 56 puntos con los drivers | Correcta en el esquema, verificada con el script de TEC |
| Mapa de puntos a datos | Correcto, verificado con `mapa.py` |
| Placa fabricada y encendida | **Sin registro** |
| Corriente, temperatura, brillo y lectura a distancia | **Sin registro** |

El diseño es coherente en los archivos, pero eso no garantiza que funcione bien una vez armado.

### Pruebas sugeridas antes de fabricar las 24
Armar una sola placa y comprobar, en este orden:
1. **Componentes:** que las patas de los transistores y la polaridad de los LED coincidan con la placa.
2. **Sin energía:** continuidad y ausencia de cortos.
3. **Solo 3,3 V**, con los LED apagados.
4. **10 V con fuente limitada en corriente:** primero un punto y después los 56 con `Banco.ino`.
5. **Cambio de banco:** que A se apague antes de que encienda B.
6. **Plena carga:** corriente, temperatura de U1 y U2, y brillo parejo. Hace falta otro programa, porque `Banco.ino` enciende cada LED solo un 7,5 % del tiempo.
7. **Al sol y a distancia:** si se lee bien.

Los puntos más delicados son el margen de tensión (cuatro LED en serie con solo 10 V) y el brillo a pleno sol, que el paquete no calcula.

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
