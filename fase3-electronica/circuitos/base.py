"""Entorno de KiCad para SKiDL y catálogo de piezas con su código LCSC.

Estado del código LCSC:
- "verificado": código, MPN, encapsulado y tensión revisados en el buscador de JLCPCB (18/12/2026).
  El stock cambia: se vuelve a mirar al pedir.
- "comprar aparte": pieza sin stock en JLCPCB; se compra a otro distribuidor y se suelda a mano.
"""
import os
from contextlib import contextmanager
from pathlib import Path

AQUI = Path(__file__).resolve().parent
SALIDA_KICAD = AQUI.parent / "salida" / "kicad"
LIB_PROPIA = SALIDA_KICAD / "letrero.kicad_sym"

APPS_KICAD = [os.environ.get("KICAD_APP", ""), "/Applications/KiCad/KiCad.app", "/Applications/KiCad.app"]


def kicad_app() -> Path:
    for ruta in APPS_KICAD:
        if ruta and (Path(ruta) / "Contents" / "SharedSupport" / "symbols").is_dir():
            return Path(ruta)
    raise FileNotFoundError("No se encontró KiCad 10. Instálalo o define KICAD_APP con la ruta a KiCad.app")


def kicad_cli() -> Path:
    return kicad_app() / "Contents" / "MacOS" / "kicad-cli"


def kicad_python() -> Path:
    return kicad_app() / "Contents" / "Frameworks" / "Python.framework" / "Versions" / "Current" / "bin" / "python3"


def configurar_entorno() -> None:
    soporte = kicad_app() / "Contents" / "SharedSupport"
    os.environ["KICAD10_SYMBOL_DIR"] = str(soporte / "symbols")
    os.environ["KICAD10_FOOTPRINT_DIR"] = str(soporte / "footprints")
    binarios = str(kicad_app() / "Contents" / "MacOS")
    if binarios not in os.environ["PATH"].split(os.pathsep):
        os.environ["PATH"] = binarios + os.pathsep + os.environ["PATH"]


# clave: (biblioteca, símbolo, huella, valor, MPN, LCSC, estado)
PIEZAS = {
    # TLC5926 y no TLC5927: misma hoja (SLVS677C), mismo pinout y fórmula de corriente; el TLC5927IDBQR no
    # tiene stock (7 u. en LCSC) y el TLC5926IDBQR sí. Solo se pierde la detección de LED en corto.
    "TLC592x": ("letrero", "TLC592x", "Package_SO:SSOP-24_3.9x8.7mm_P0.635mm", "TLC5926IDBQR", "TLC5926IDBQR",
                "C181595", "verificado"),
    "LMR33630": ("Regulator_Switching", "LMR33630ADDA", "Package_SO:Texas_HSOP-8-1EP_3.9x4.9mm_P1.27mm_ThermalVias",
                 "LMR33630ADDAR", "LMR33630ADDAR", "C841384", "verificado"),
    "AMS1117": ("Regulator_Linear", "AMS1117-3.3", "Package_TO_SOT_SMD:SOT-223-3_TabPin2", "AMS1117-3.3",
                "AMS1117-3.3", "C6186", "verificado"),
    "LVC245": ("Logic_LevelTranslator", "SN74LVC245APW", "Package_SO:TSSOP-20_4.4x6.5mm_P0.65mm", "SN74LVC245APWR",
               "SN74LVC245APWR", "C7848", "verificado"),
    "LED": ("Device", "LED", "LED_THT:LED_Oval_W5.2mm_H3.8mm", "C5SMF-AJS-CU0V0342", "C5SMF-AJS-CU0V0342",
            "C20506534", "comprar aparte"),
    "SMAJ30A": ("Diode", "SMAJ30A", "Diode_SMD:D_SMA", "SMAJ30A", "SMAJ30A", "C113965", "verificado"),
    "SMBJ30A": ("Diode", "SMAJ30A", "Diode_SMD:D_SMB", "SMBJ30A", "SMBJ30A", "C353368", "verificado"),
    "SS34": ("Device", "D_Schottky", "Diode_SMD:D_SMA", "SS34", "SS34", "C8678", "verificado"),
    "ESP32S3": ("RF_Module", "ESP32-S3-WROOM-1", "RF_Module:ESP32-S3-WROOM-1", "ESP32-S3-WROOM-1-N16R8",
                "ESP32-S3-WROOM-1-N16R8", "C2913202", "verificado"),
    "A7670SA": ("letrero", "A7670SA", "letrero:SIMCom_A7670_LGA-88_24x24mm", "A7670SA-LASC", "A7670SA-LASC",
                "C18548276", "verificado"),
    "MAXM10S": ("RF_GPS", "MAX-M10S", "RF_GPS:ublox_MAX", "MAX-M10S-00B", "MAX-M10S-00B", "C4153167", "verificado"),
    "OPT3001": ("letrero", "OPT3001", "Package_SON:WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm", "OPT3001DNPR", "OPT3001DNPR",
                "C90462", "verificado"),
    "SHT40": ("Sensor_Humidity", "SHT4x", "Sensor_Humidity:Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad",
              "SHT40-AD1B-R2", "SHT40-AD1B-R2", "C2909890", "verificado"),
    "LIS3DH": ("Sensor_Motion", "LIS3DH", "Package_LGA:LGA-16_3x3mm_P0.5mm_LayoutBorder3x5y", "LIS3DHTR", "LIS3DHTR",
               "C15134", "verificado"),
    "INA226": ("Sensor_Energy", "INA226", "Package_SO:TSSOP-10_3x3mm_P0.5mm", "INA226AIDGSR", "INA226AIDGSR",
               "C49851", "verificado"),
    "TCA9535": ("Interface_Expansion", "TCA9535PWR", "Package_SO:TSSOP-24_4.4x7.8mm_P0.65mm", "TCA9535PWR",
                "TCA9535PWR", "C130204", "verificado"),
    "AVC4T245": ("Logic_LevelTranslator", "SN74AVC4T245PW", "Package_SO:TSSOP-16_4.4x5mm_P0.65mm",
                 "SN74AVC4T245PWR", "SN74AVC4T245PWR", "C81461", "verificado"),
    "SP3485": ("Interface_UART", "SP3485EN", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", "SP3485EN-L/TR",
               "SP3485EN-L/TR", "C8963", "verificado"),
    "SN65HVD230": ("Interface_CAN_LIN", "SN65HVD230", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", "SN65HVD230DR",
                   "SN65HVD230DR", "C12084", "verificado"),
    "USBLC6": ("Power_Protection", "USBLC6-2SC6", "Package_TO_SOT_SMD:SOT-23-6", "USBLC6-2SC6", "USBLC6-2SC6",
               "C7519", "verificado"),
    "2N7002": ("Transistor_FET", "2N7002", "Package_TO_SOT_SMD:SOT-23", "2N7002", "2N7002", "C8545", "verificado"),
    "NMOS60V": ("Transistor_FET", "Q_NMOS_GSD", "Package_TO_SOT_SMD:SOT-23", "AO3422", "AO3422(XBLW)",
                "C22451428", "verificado"),
    "USBC": ("Connector", "USB_C_Receptacle_USB2.0_16P", "Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12",
             "TYPE-C-31-M-12", "TYPE-C-31-M-12", "C165948", "verificado"),
    "SIM": ("Connector", "SIM_Card", "Connector_Card:nanoSIM_GCT_SIM8060-6-0-14-00", "SIM8060-6-0-14-00",
            "SIM8060-6-0-14-00-A", "C6296715", "verificado"),
    "UFL": ("Connector", "Conn_Coaxial", "Connector_Coaxial:U.FL_Hirose_U.FL-R-SMT-1_Vertical", "U.FL-R-SMT-1",
            "U.FL-R-SMT-1(10)", "C88373", "verificado"),
    "IDC2x5": ("Connector_Generic", "Conn_02x05_Odd_Even", "Connector_IDC:IDC-Header_2x05_P2.54mm_Vertical",
               "IDC 2x5", "DC3-2.54-10PAS", "C2977596", "verificado"),
    "BORNERA2": ("Connector_Generic", "Conn_01x02", "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-3-2-5.08_1x02_P5.08mm_Horizontal",
                 "Bornera 2p 5.08", "DB128L-5.08-2P-GN-S", "C395868", "verificado"),
    "BORNERA3": ("Connector_Generic", "Conn_01x03", "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-3-5.08_1x03_P5.08mm_Horizontal",
                 "Bornera 3p 5.08", "DB128L-5.08-3P-GN-S", "C395869", "verificado"),
    "BORNERA4": ("Connector_Generic", "Conn_01x04", "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-3-4-5.08_1x04_P5.08mm_Horizontal",
                 "Bornera 4p 5.08", "DB128L-5.08-4P-GN-S", "C2827883", "verificado"),
    "JST4": ("Connector_Generic", "Conn_01x04", "Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal",
             "JST-SH 4p", "SM04B-SRSS-TB(LF)(SN)", "C160404", "verificado"),
    "PIN1x4": ("Connector_Generic", "Conn_01x04", "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical",
               "Tira 1x4", "PZ254V-11-04P", "C2691448", "verificado"),
    "PIN1x2": ("Connector_Generic", "Conn_01x02", "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical",
               "Puente 1x2", "PZ254V-11-02P", "C492401", "verificado"),
    "PIN2x5": ("Connector_Generic", "Conn_02x05_Odd_Even", "Connector_PinHeader_2.54mm:PinHeader_2x05_P2.54mm_Vertical",
               "Tira 2x5", "PZ254V-12-10P", "C492422", "verificado"),
    "PULSADOR": ("Switch", "SW_Push", "Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A", "TS-1187A", "TS-1187A-B-A-B",
                 "C318884", "verificado"),
    "AGUJERO_M4": ("Mechanical", "MountingHole", "MountingHole:MountingHole_4.3mm_M4", "M4", "", "", "-"),
    "AGUJERO_M3": ("Mechanical", "MountingHole", "MountingHole:MountingHole_3.2mm_M3", "M3", "", "", "-"),
}

# Pasivos: (símbolo, huella por defecto)
PASIVOS = {
    "R": ("Device", "R", "Resistor_SMD:R_0603_1608Metric"),
    "C": ("Device", "C", "Capacitor_SMD:C_0603_1608Metric"),
    "CP": ("Device", "C_Polarized", "Capacitor_SMD:CP_Elec_8x10"),
    "CP_POLIMERO": ("Device", "C_Polarized", "Capacitor_SMD:CP_Elec_6.3x5.9"),
    "L": ("Device", "L", "Inductor_SMD:L_Bourns_SRP7028A_7.3x6.6mm"),
    "F": ("Device", "Fuse", "Fuse:Fuse_1206_3216Metric"),
    "LED_SMD": ("Device", "LED", "LED_SMD:LED_0603_1608Metric"),
}
# Pasivos elegidos en el buscador de JLCPCB (18/12/2026): (valor, huella) -> (LCSC, MPN). Las MLCC llevan
# tensión de sobra (25-50 V) porque las X5R pierden capacidad con la tensión aplicada.
R0603, C0603, C0805, C1206 = "R_0603_1608Metric", "C_0603_1608Metric", "C_0805_2012Metric", "C_1206_3216Metric"
CATALOGO_PASIVOS = {
    ("0", R0603): ("C21189", "0603WAF0000T5E"), ("10", R0603): ("C22859", "0603WAF100JT5E"),
    ("22", R0603): ("C23345", "0603WAF220JT5E"), ("33", R0603): ("C23140", "0603WAF330JT5E"),
    ("100", R0603): ("C22775", "0603WAF1000T5E"), ("931", R0603): ("C103878", "RTT039310FTP"),
    ("1k", R0603): ("C21190", "0603WAF1001T5E"), ("1000", R0603): ("C21190", "0603WAF1001T5E"),
    ("4.7k", R0603): ("C23162", "0603WAF4701T5E"), ("5.1k", R0603): ("C23186", "0603WAF5101T5E"),
    ("10k", R0603): ("C25804", "0603WAF1002T5E"), ("20k", R0603): ("C4184", "0603WAF2002T5E"),
    ("35.7k", R0603): ("C103569", "RTT033572FTP"), ("43.2k", R0603): ("C2930102", "FRC0603F4322TS"),
    ("100k", R0603): ("C25803", "0603WAF1003T5E"), ("120", "R_1206_3216Metric"): ("C17909", "1206W4F1200T5E"),
    ("100nF", C0603): ("C14663", "CC0603KRX7R9BB104"), ("100nF/50V", C0603): ("C14663", "CC0603KRX7R9BB104"),
    ("1uF", C0603): ("C15849", "CL10A105KB8NNNC"),
    ("10uF", C0805): ("C15850", "CL21A106KAYNNNE"), ("10uF/16V", C0805): ("C15850", "CL21A106KAYNNNE"),
    ("22uF/10V", C0805): ("C45783", "CL21A226MAQNNNE"),
    ("22uF", C1206): ("C12891", "CL31A226KAHNNNE"), ("22uF/10V", C1206): ("C12891", "CL31A226KAHNNNE"),
    ("22uF/16V", C1206): ("C12891", "CL31A226KAHNNNE"),
    ("10uF/50V", "C_1210_3225Metric"): ("C18739", "CL32B106KBJNFNE"),
    ("100uF/50V", "CP_Elec_8x10"): ("C2836439", "RVT100UF50V67RV0040"),
    ("47uF/35V", "CP_Elec_6.3x7.7"): ("C47023116", "RVT35V47M6X8"),
    ("330uF/6.3V", "CP_Elec_6.3x5.9"): ("C139569", "6SVPC330M"),
    ("15uH", "L_Bourns_SRP7028A_7.3x6.6mm"): ("C1847948", "SRP7028A-150M"),
    ("10uH", "L_Bourns_SRP7028A_7.3x6.6mm"): ("C2687402", "SRP7028A-100M"),
    ("27nH", "L_0402_1005Metric"): ("C12669", "LQG15HS27NJ02D"),
    ("3A", "Fuse_1206_3216Metric"): ("C354897", "1206T3A63V"),
    ("2A", "Fuse_1206_3216Metric"): ("C136345", "JFC1206-1200FS"),
    ("1.5A", "Fuse_1206_3216Metric"): ("C151143", "046801.5NRHF"),
    ("verde", "LED_0603_1608Metric"): ("C2986059", "19-217/GHC-YR1S2/6T"),
    ("azul", "LED_0603_1608Metric"): ("C2986058", "19-217/BHC-ZL1M2RY/6T"),
}


def pieza(clave: str, dnp: bool = False, **campos):
    from skidl import Part

    lib, simbolo, huella, valor, mpn, lcsc, estado = PIEZAS[clave]
    ruta_lib = str(LIB_PROPIA) if lib == "letrero" else lib
    p = Part(ruta_lib, simbolo, footprint=huella, value=valor)
    p.fields.update({"MPN": mpn, "LCSC": lcsc, "Estado LCSC": estado, **campos})
    p.dnp = dnp
    return p


_GRUPOS: list[str] = []


@contextmanager
def junto_a(ref: str):
    """Los pasivos creados dentro del bloque se colocan en la PCB al lado de `ref`."""
    _GRUPOS.append(ref)
    try:
        yield
    finally:
        _GRUPOS.pop()


def pasivo(tipo: str, valor: str, huella: str | None = None, dnp: bool = False, nota: str = "", grupo: str = ""):
    from skidl import Part

    lib, simbolo, huella_defecto = PASIVOS[tipo]
    huella = huella or huella_defecto
    p = Part(lib, simbolo, footprint=huella, value=valor)
    lcsc, mpn = CATALOGO_PASIVOS.get((valor, huella.split(":")[1]), ("", ""))
    p.fields.update({"MPN": mpn, "LCSC": lcsc, "Estado LCSC": "verificado" if lcsc else "elegir", "Nota": nota})
    grupo = grupo or (_GRUPOS[-1] if _GRUPOS else "")
    if grupo:
        p.fields["Grupo PCB"] = grupo  # pieza junto a la que se coloca en la PCB
    p.dnp = dnp
    return p


def bandera(*redes):
    """PWR_FLAG: le dice al ERC de KiCad que la red está alimentada (bornera, bobina o diodo)."""
    from skidl import Part

    import builtins

    for red in redes:
        f = Part("power", "PWR_FLAG", footprint="")
        f.ref = f"#FLG{sum(x.name == 'PWR_FLAG' for x in builtins.default_circuit.parts):02d}"
        f[1] += red


def sin_conexion(parte, *nombres):
    """Pines que se dejan libres a propósito: KiCad dibuja la marca de no conexión."""
    import builtins

    for nombre in nombres:
        for x in parte.pins:
            if x.name == nombre or str(x.num) == nombre:
                builtins.NC += x
