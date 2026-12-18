# Letrero LED solar VMS sobre chata

Letrero de mensaje variable (VMS) con energía solar, montado en un remolque (chata) para señalización vial en Bolivia. Se desarrolla por fases. Los requisitos están en [docs/00-requisitos-producto.md](docs/00-requisitos-producto.md).

| Fase | Contenido | Estado |
|---|---|---|
| 1 | Chata: estructura, mástil, giro, estabilizadores, cajón | ✅ Planos rev. B |
| 2 | Pantalla LED ámbar P20: legibilidad, módulos, gabinete, mensajes | ✅ Planos rev. B |
| 3 | Electrónica: módulo LED, controlador ESP32-S3 + 4G, sensores, KiCad | ✅ Esquemáticos, BOM con LCSC, PCB del módulo, del controlador y del sensor (autorruteadas, por revisar) |
| 4 | Energía (solar y baterías) | Pendiente |
| 5 | Software | Pendiente |
| 6 | Integración y pruebas | Pendiente |

## Fase 1: chata
Todo es paramétrico: las medidas están en `fase1-chata/params.py`, y los cálculos, los planos y la lista de materiales se generan desde ahí.

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
cd fase1-chata
../.venv/bin/python build.py          # memoria, planos PDF/DXF, archivos CNC, BOM
../.venv/bin/python -m pytest         # pruebas de los cálculos
../.venv/bin/python -m calc.resumen   # solo las verificaciones
```

### Salidas (`fase1-chata/salida/`)
- `planos/PLANOS_FASE1_CHATA.pdf`: las 7 láminas A3 en un solo PDF.
- `planos/L-0X_*.pdf` y `.dxf`: cada lámina por separado. El DXF está en mm y a escala 1:1.
- `planos/CNC_cajon_*.dxf`: desarrollos de chapa listos para corte CNC.
- `bom_piezas.csv` y `bom_compra_tubos.csv`: lista de materiales y compra de tubos.
- `docs/fase1/memoria-calculo.md`: resultados de todas las verificaciones.

| Lámina | Contenido |
|---|---|
| L-01 | Conjunto general: transporte, operación, planta y datos principales |
| L-02 | Chasis |
| L-03 | Lanza en A, acoplador de inercia y rueda jockey |
| L-04 | Mástil telescópico, base giratoria y winche |
| L-05 | Bastidor de la pantalla y soporte solar inclinable |
| L-06 | Cajón de baterías (desarrollo CNC) |
| L-07 | Estabilizadores, luces y conector |

Los criterios y los cambios respecto del plan están en [docs/fase1/criterios.md](docs/fase1/criterios.md).

## Fase 2: pantalla
Las medidas están en `fase2-pantalla/params.py`. El paquete `comun/` (lámina A3 y verificaciones) lo comparten las dos fases.

```bash
cd fase2-pantalla
../.venv/bin/python build.py          # memoria, planos, catálogo de mensajes, mapas de bits
../.venv/bin/python -m pytest         # pruebas
../.venv/bin/python -m calc.resumen   # solo las verificaciones
```

El cálculo de acople corre las verificaciones de la Fase 1 con el peso real de la pantalla:
`cd fase1-chata && ../.venv/bin/python -m calc.resumen --pantalla-kg 80`.

### Salidas (`fase2-pantalla/salida/`)
- `planos/PLANOS_FASE2_PANTALLA.pdf`, y cada lámina en PDF y DXF.
- `mensajes/catalogo_mensajes.png|pdf`: vista previa de los mensajes tipo en la matriz de 96 × 56.
- `firmware/fuentes.json` y `pictogramas.json`: mapas de bits para la Fase 5.
- `docs/fase2/memoria-calculo.md`: resultados y verificaciones.

| Lámina | Contenido |
|---|---|
| P-01 | Gabinete: frente, dorso con los pernos al bastidor de la Fase 1, corte y detalle |
| P-02 | Módulo P20 de 320 × 160: mecánica, óptica, interfaz y conector |
| P-03 | Distribución de datos y energía por columna, dirección de píxeles |

Los criterios y las normas usadas están en [docs/fase2/criterios.md](docs/fase2/criterios.md).

## Fase 3: electrónica
Los parámetros están en `fase3-electronica/params.py`, que también lee la Fase 2. Los circuitos se describen en Python con [SKiDL](https://github.com/devbisme/skidl) y se exportan a KiCad 10.

```bash
brew install --cask kicad              # KiCad 10 (una vez)
cd fase3-electronica
../.venv/bin/python build.py           # cálculos, memoria, KiCad (netlist, esquemático, ERC, BOM, PCB, DRC), láminas
../.venv/bin/python build.py --sin-kicad
../.venv/bin/python build.py --rutear     # además rutea las PCB con Freerouting (15-60 min por placa)
../.venv/bin/python -m pytest
```

Si KiCad no está en `/Applications`, se puede indicar con `KICAD_APP=/ruta/KiCad.app`.

Freerouting solo hace falta con `--rutear`. Hay que bajar el binario `freerouting-cli` de macOS arm64 desde
[las versiones de Freerouting](https://github.com/freerouting/freerouting/releases) (v2.6.0) y comparar su SHA-256 con el
publicado. Va en `herramientas/freerouting/freerouting-cli`, que git ignora, o en otra ruta indicada con `FREEROUTING=...`.
Sin `--rutear`, el build reimporta el último ruteo guardado (`<placa>.ses`) mientras la colocación no cambie.

### Salidas (`fase3-electronica/salida/`)
- `kicad/modulo`, `kicad/controlador`, `kicad/sensor_luz`: esquemático (`.kicad_sch`), netlist y conectividad. Cada una trae además su `.kicad_pcb` (4 capas en el módulo y el controlador, 2 en el sensor), el ruteo de Freerouting (`.ses` y su firma `.ses.sha256`) y el `.kicad_pro` con las reglas.
- `kicad/letrero.kicad_sym` y `kicad/letrero.pretty`: símbolos propios (TLC592x, A7670SA y OPT3001) y la huella del A7670SA.
- `bom/BOM_*.csv`: listas de materiales en el formato de JLCPCB, con código LCSC y estado (`verificado`, `confirmar` o `elegir`). El módulo tiene dos BOM: `2LED` para el prototipo y `4LED` para el diseño completo.
- `planos/PLANOS_FASE3_ELECTRONICA.pdf`: láminas E-01 (bloques) y E-02 (cableado).
- `docs/fase3/memoria-calculo.md`: resultados y verificaciones.

Los criterios, las fuentes y los pendientes están en [docs/fase3/criterios.md](docs/fase3/criterios.md).
