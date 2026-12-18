# Letrero LED solar VMS sobre chata

Letrero de mensaje variable (VMS) con energía solar, montado en un remolque (chata) para señalización vial en Bolivia. Se desarrolla por fases. Los requisitos están en [docs/00-requisitos-producto.md](docs/00-requisitos-producto.md).

| Fase | Contenido | Estado |
|---|---|---|
| 1 | Chata: estructura, mástil, giro, estabilizadores, cajón | ✅ Planos rev. B |
| 2 | Pantalla LED ámbar P20: legibilidad, módulos, gabinete, mensajes | ✅ Planos rev. A |
| 3 | Electrónica | Pendiente |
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
`cd fase1-chata && ../.venv/bin/python -m calc.resumen --pantalla-kg 81`.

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
