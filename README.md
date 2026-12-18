# Letrero LED solar VMS sobre chata

Letrero de mensaje variable (VMS) con energía solar, montado en un remolque (chata) para señalización vial en Bolivia. Se desarrolla por fases. Los requisitos están en [docs/00-requisitos-producto.md](docs/00-requisitos-producto.md).

| Fase | Contenido | Estado |
|---|---|---|
| 1 | Chata: estructura, mástil, giro, estabilizadores, cajón | ✅ Planos rev. A |
| 2 | Pantalla LED | Pendiente |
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
