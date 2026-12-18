# Requisitos del producto: letrero LED solar de mensaje variable (VMS) remolcable

## 1. Propósito
Señalización temporal y móvil para carreteras y vías urbanas de Bolivia: obras, desvíos, límites de velocidad, eventos y avisos de emergencia. El equipo es autónomo (energía solar) y se gestiona a distancia.

## 2. Referencias visuales
Las imágenes de `imagenes/` muestran un remolque de un eje con estos elementos: mástil telescópico, pantalla LED full-matrix, panel solar sobre la pantalla, gatos estabilizadores y gestión desde una tablet. La imagen 10 muestra una variante fija en poste con radar de velocidad, que queda para una fase futura.

## 3. Requisitos generales
| ID | Requisito | Fase |
|---|---|---|
| RG-01 | Operar en el altiplano (>3500 m, −15 °C a 25 °C, alta radiación UV), los valles y los llanos (hasta 45 °C, humedad y lluvia intensa) | Todas |
| RG-02 | Remolcable por una camioneta con bola de 2"; freno de inercia si el peso pasa de 750 kg | 1 |
| RG-03 | Instalación por una sola persona en menos de 15 minutos, sin herramientas eléctricas | 1 |
| RG-04 | Pantalla de 2200 × 1300 mm, ámbar P20 (96 × 56 px), con brillo automático. Letra ≥ 305 mm en vías urbanas (3 líneas × 8 caracteres) y ≥ 457 mm en carretera (2 líneas × 6 caracteres), según el MUTCD; lectura ≥ 150 m en ciudad y ≥ 200 m en carretera | 2 |
| RG-05 | Texto en 3 líneas (urbano) o 2 líneas (carretera) y pictogramas (límite de velocidad, obras, flechas) | 2 / 5 |
| RG-06 | Autonomía mínima de 5 días sin sol con un mensaje típico | 4 |
| RG-07 | Gestión remota (4G/GPS) y local (Wi-Fi/Bluetooth desde una tablet o un celular) | 3 / 5 |
| RG-08 | Antirrobo: candados, tornillería de seguridad, alarma y geocerca GPS | 1 / 3 |
| RG-09 | Gabinete de pantalla y de electrónica IP65 | 2 / 3 |
| RG-10 | Mantenimiento: componentes que se consigan en Bolivia o que se importen con facilidad | Todas |

## 4. Fases
1. **Chata (remolque)**: estructura, mástil, giro, estabilizadores, cajón y planos de fabricación. *(en curso)*
2. Pantalla LED: módulos, pitch, colores, gabinete y estructura.
3. Electrónica: controlador, drivers, sensores, comunicaciones y PCB.
4. Energía: balance, paneles, MPPT, baterías y autonomía. Ajusta el cajón y el soporte solar de la Fase 1.
5. Software: firmware y app/web de gestión.
6. Integración, pruebas de campo y documentación de producto.
