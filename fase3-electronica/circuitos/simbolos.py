"""Biblioteca de símbolos propia (letrero.kicad_sym) para las piezas que KiCad 10 no trae.

Los pines salen de las hojas de datos:
- TLC592x DBQ (SSOP-24): TI SLVS677C, sección 6 (TLC5926 y TLC5927 comparten pinout).
- A7670SA (LGA-88): SIMCom A7670 Series Hardware Design V1.00, tabla 3. Solo los pines usados y las masas.
- OPT3001 DNP (USON-6): TI SBOS681C, sección 6.
"""
from pathlib import Path

PASO = 2.54

GND_A7670 = [2, 17, 18, 29, 39, 45, 46, 54, 58, 59, 61, 62, 63, 64, 65] + list(range(69, 89))

# (nombre, número, tipo eléctrico, lado)
SIMBOLOS = {
    "TLC592x": {
        "ref": "U", "huella": "Package_SO:SSOP-24_3.9x8.7mm_P0.635mm",
        "hoja": "https://www.ti.com/lit/ds/symlink/tlc5927.pdf",
        "pines": [("VDD", 24, "power_in", "I"), ("SDI", 2, "input", "I"), ("CLK", 3, "input", "I"),
                  ("LE", 4, "input", "I"), ("~{OE}", 21, "input", "I"), ("R-EXT", 23, "passive", "I"),
                  ("SDO", 22, "output", "I"), ("GND", 1, "power_in", "I")]
                 + [(f"OUT{i}", 5 + i, "open_collector", "D") for i in range(16)],
    },
    "A7670SA": {
        "ref": "U", "huella": "letrero:SIMCom_A7670_LGA-88_24x24mm",
        "hoja": "https://www.simcom.com/product/A7670X.html",
        "pines": [("VBAT", n, "power_in", "I") for n in (55, 56, 57)]
                 + [("PWRKEY", 1, "input", "I"), ("RESET", 16, "input", "I"), ("RXD", 10, "input", "I"),
                    ("DTR", 3, "input", "I"), ("RTS", 8, "input", "I"), ("USB_BOOT", 6, "input", "I"),
                    ("VBUS", 24, "input", "I"), ("USB_DP", 27, "bidirectional", "I"),
                    ("USB_DM", 28, "bidirectional", "I")]
                 + [("TXD", 9, "output", "D"), ("CTS", 7, "output", "D"), ("RI", 4, "output", "D"),
                    ("STATUS", 66, "output", "D"), ("NETLIGHT", 52, "output", "D"),
                    ("VDD_1V8", 15, "power_out", "D"), ("SIM_VDD", 30, "power_out", "D"),
                    ("SIM_DATA", 31, "bidirectional", "D"), ("SIM_CLK", 32, "output", "D"),
                    ("SIM_RST", 33, "output", "D"), ("SIM_DET", 34, "input", "D"),
                    ("RF_ANT", 60, "bidirectional", "D")]
                 + [("GND", n, "power_in", "I") for n in GND_A7670],
    },
    "OPT3001": {
        "ref": "U", "huella": "Package_SON:WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm",
        "hoja": "https://www.ti.com/lit/ds/symlink/opt3001.pdf",
        "pines": [("VDD", 1, "power_in", "I"), ("ADDR", 2, "input", "I"), ("GND", 3, "power_in", "I"),
                  ("SCL", 4, "input", "D"), ("INT", 5, "open_collector", "D"), ("SDA", 6, "bidirectional", "D"),
                  ("EP", 7, "passive", "I")],
    },
}


def _fuente(alto=1.27):
    return f"(effects (font (size {alto} {alto})))"


def _propiedad(nombre, valor, x, y, oculta=False):
    oculto = " (hide yes)" if oculta else ""
    return f'(property "{nombre}" "{valor}" (at {x:g} {y:g} 0) (effects (font (size 1.27 1.27)){oculto}))'


def _simbolo(nombre: str, s: dict) -> str:
    # Las masas repetidas comparten posición (pines apilados) para no alargar el símbolo
    izq, der, vistos = [], [], set()
    for pin in s["pines"]:
        lado = izq if pin[3] == "I" else der
        apilado = (pin[0], pin[3]) in vistos and pin[2].startswith("power")
        lado.append((pin, apilado))
        vistos.add((pin[0], pin[3]))
    filas = max(sum(not a for _, a in izq), sum(not a for _, a in der))
    alto = (filas + 1) * PASO
    ancho = 12.7
    y0 = alto / 2
    cuerpo = (f"(rectangle (start {-ancho:g} {y0:g}) (end {ancho:g} {-y0:g}) "
              f"(stroke (width 0.254) (type default)) (fill (type background)))")
    pines = []
    for lado, x, ang in ((izq, -ancho - PASO, 0), (der, ancho + PASO, 180)):
        y = y0 - PASO
        for (nom, num, tipo, _), apilado in lado:
            if apilado:
                y += PASO
            oculto = " (hide yes)" if apilado else ""
            pines.append(f'(pin {tipo} line (at {x:g} {y:g} {ang}) (length {PASO:g}){oculto} '
                         f'(name "{nom}" {_fuente()}) (number "{num}" {_fuente()}))')
            y -= PASO
    props = [
        _propiedad("Reference", s["ref"], -ancho, y0 + 1.27),
        _propiedad("Value", nombre, ancho, y0 + 1.27),
        _propiedad("Footprint", s["huella"], 0, -y0 - 2.54, True),
        _propiedad("Datasheet", s["hoja"], 0, -y0 - 5.08, True),
        _propiedad("Description", f"{nombre} (biblioteca del proyecto letrero)", 0, -y0 - 7.62, True),
    ]
    return (f'(symbol "{nombre}" (pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes)\n  '
            + "\n  ".join(props)
            + f'\n  (symbol "{nombre}_0_1" {cuerpo})\n  (symbol "{nombre}_1_1"\n    '
            + "\n    ".join(pines) + "\n  )\n)")


def escribir(ruta: Path) -> Path:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    cuerpo = "\n".join(_simbolo(n, s) for n, s in SIMBOLOS.items())
    ruta.write_text(f'(kicad_symbol_lib (version 20241209) (generator "letrero")\n{cuerpo}\n)\n', encoding="utf-8")
    return ruta
