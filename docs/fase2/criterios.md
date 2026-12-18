# Fase 2: criterios de diseño de la pantalla

## Decisiones

| Tema | Decisión |
|---|---|
| Color | Ámbar monocromo (AlInGaP, ~590 nm) |
| Paso | **P20**, un paso normalizado de la industria (P10, P16, P20, P25, P31.25) |
| Matriz | 96 × 56 px = 42 módulos de 320 × 160 mm (16 × 8 px) en 6 columnas por 7 filas |
| Píxel | **Rev. B:** 2 cadenas de 2 LED ovalados de 5 mm en serie (4 LED), cada cadena en su canal. El prototipo monta 1 cadena. Si un LED falla abierto, el driver lo detecta |
| Módulos | Diseño propio. La Fase 2 fija mecánica, óptica e interfaz; la Fase 3 hace el esquemático y la PCB |
| Frente | Ventana de policarbonato de 4 mm con UV, en un marco abisagrado arriba |
| Gabinete | Aluminio 5052 de 2 mm, IP65, con la envolvente de 2200 × 1300 × 150 que fijó la Fase 1 |
| Alimentación | **Rev. B:** bus de 24 V por columna y un buck de 24 → 6 V en cada módulo; una cadena de datos por columna |

## Normas y referencias

Bolivia no tiene norma de VMS. El manual de dispositivos de control de la ABC solo fija, para la tipografía de las señales fijas, una relación ancho:alto de 1:1.4. Por eso se usan las siguientes referencias:

| Criterio | Valor adoptado | Fuente |
|---|---|---|
| Altura de letra en vías < 72 km/h | ≥ 305 mm (12") → **320 mm** (16 filas) | MUTCD 2009, sección 2L |
| Altura de letra en vías ≥ 72 km/h | ≥ 457 mm (18") → **460 mm** (23 filas) | MUTCD 2009, sección 2L y 6F (señales portátiles) |
| Distancia de lectura | 40 ft por pulgada de letra (FHWA, conservador) y 7 m por cm de letra (estudio danés) | FHWA; Trafitec, *Legibility of LED-based VMS* |
| Distancia mínima en obras | ≥ 190 m | Manual argentino de señalización transitoria, como referencia regional |
| Tiempo de lectura | ≥ 4 s por fase de mensaje | Práctica FHWA para PCMS |
| Borde inferior | ≥ 2.1 m sobre la calzada en operación | MUTCD; ya lo cumple la chata de la Fase 1 |
| Luminancia, haz, color y contraste | Prestaciones de la EN 12966 (clases L, B, C, R). Objetivo de diseño: 12 000 cd/m² en eje | EN 12966. **Hay que confirmar la clase L3 con la norma comprada** |

El MUTCD admite 8 caracteres por línea en los PCMS. La fuente urbana da 8 por línea en 3 líneas. La de carretera da 6 por línea en 2 líneas, con letra de 460 mm.

## Fuentes y pictogramas
- Es una sola tipografía de trazos que se rasteriza a cualquier tamaño (`fase2-pantalla/matriz/fuentes.py`).
  - Urbana: 16 × 10 px con trazo de 2 px.
  - Carretera: 23 × 14 px con trazo de 3 px.
- Es más estrecha que el 1:1.4 de la ABC (0.62 en lugar de 0.71). Así entran 8 caracteres por línea. **Se acepta porque el MUTCD prioriza la altura y la cantidad de caracteres.**
- Mayúsculas sin tildes, con la Ñ. Las vocales con tilde se muestran sin ella.
- En ámbar no hay rojo. El anillo del límite de velocidad y el octógono de PARE se reconocen solo por la forma: **hay que confirmar con la ABC o el municipio que se aceptan en monocromo**.
- Al componer un mensaje se rechazan los textos que no entran, con un error que dice cuántos caracteres caben.

## Cambios respecto del supuesto de la Fase 1
1. **Peso de la pantalla: unos 81 kg en lugar de 150 kg.** Con ese peso la chata rev. A no cumplía: FS al vuelco de 1.46 y 0.94, y carga en la lanza de 12.1 %. **Resuelto en la rev. B de la chata**:
   - mástil detrás del eje (x = −150);
   - chasis +100 mm adelante;
   - gatos delanteros +100 mm.

   Ahora la carga en la lanza es de 8.7 % y el FS de 1.79 y 1.15. Ver [criterios de la Fase 1](../fase1/criterios.md). La verificación de acople corre los cálculos de la chata con el peso real en cada build.
2. Los 2 pernos de la viga del bastidor (L-05) quedan 90 mm por encima del techo de la pantalla. Se resuelve con 2 **orejas** de aluminio de 8 mm en el dorso, que sirven también para izar la pantalla.
3. Los 8 pernos de los postes caen sobre los refuerzos verticales de ±600 mm. El patrón sale de `agujeros_bastidor_gabinete()` en `fase1-chata/params.py` y lo usan las dos fases.

## Pendientes
- Comprar la EN 12966 y fijar las clases de luminancia, haz y contraste. El LED elegido en la Fase 3 es el Cree C5SMF-AJS (ovalado de 5 mm).
- Validar la holgura con montantes: con una mirada oblicua de 15°, el montante de 8 × 25 mm podría sombrear la columna de píxeles del borde de cada módulo. Hay que verificarlo en el prototipo.
- ~~Elegir las fuentes de 150 W y el driver de 16 canales~~: resuelto en la Fase 3 (rev. B).
- Validar el balance térmico del gabinete a pleno sol en los llanos, a 45 °C.

## Revisión B (por la Fase 3)

| Cambio | Motivo |
|---|---|
| Intensidad del LED: de 3.0 cd supuesto a **1.52 cd** a 20 mA (mínimo del bin U0 del Cree C5SMF-AJS-CU0V) | Con el LED real, 2 LED por píxel no garantizan 12 000 cd/m². Hacen falta 4 (2 cadenas) |
| **2 cadenas de 2 LED por píxel**; la PCB queda preparada para las 4 y el prototipo monta 2 | Decisión del usuario: "diseñar para 4, montar 2" |
| Las 6 fuentes de 150 W pasan a ser **un buck LMR33630 por cada 128 canales en cada módulo**, alimentado por un bus de 24 V por columna | Evita 6 V con 70 A en cables largos; la caída en la columna es de 0.5 V a 24 V y no afecta |
| Agujeros del módulo: de (±140, ±70) a **(±140, ±60)** | A ±70 mm chocaban con los LED de 4 por píxel de las filas 0 y 7 |
| Rieles: de C 30x15x2 a **C 50x15x2** | Cubren la nueva fila de agujeros |
| Peso: 79.7 kg (antes 81) | Sin fuentes; caja de fusibles de 1 kg y rieles más pesados |
