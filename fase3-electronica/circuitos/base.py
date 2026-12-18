"""Entorno de KiCad para SKiDL y catálogo de piezas con su código LCSC.

Estado del código LCSC:
- "verificado": consultado en lcsc.com / jlcpcb.com durante el diseño (dic. 2026).
- "confirmar": pieza de catálogo básico de JLCPCB muy usada; confirmar el código al pedir.
- "elegir": genérico (valor y encapsulado); se elige al cargar la BOM en JLCPCB.
"""
import os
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
    "TLC5927": ("letrero", "TLC5927", "Package_SO:SSOP-24_3.9x8.7mm_P0.635mm", "TLC5927IDBQR", "TLC5927IDBQR",
                "C181418", "verificado"),
    "LMR33630": ("Regulator_Switching", "LMR33630ADDA", "Package_SO:Texas_HSOP-8-1EP_3.9x4.9mm_P1.27mm_ThermalVias",
                 "LMR33630ADDAR", "LMR33630ADDAR", "C841384", "verificado"),
    "AMS1117": ("Regulator_Linear", "AMS1117-3.3", "Package_TO_SOT_SMD:SOT-223-3_TabPin2", "AMS1117-3.3",
                "AMS1117-3.3", "C6186", "confirmar"),
    "LVC245": ("Logic_LevelTranslator", "SN74LVC245APW", "Package_SO:TSSOP-20_4.4x6.5mm_P0.65mm", "SN74LVC245APWR",
               "SN74LVC245APWR", "C7848", "verificado"),
    "LED": ("Device", "LED", "LED_THT:LED_Oval_W5.2mm_H3.8mm", "C5SMF-AJS-CU0V0342", "C5SMF-AJS-CU0V0342", "",
            "elegir"),
    "SMAJ30A": ("Diode", "SMAJ30A", "Diode_SMD:D_SMA", "SMAJ30A", "SMAJ30A", "", "elegir"),
    "SMBJ30A": ("Diode", "SMAJ30A", "Diode_SMD:D_SMB", "SMBJ30A", "SMBJ30A", "C353368", "verificado"),
    "SS34": ("Device", "D_Schottky", "Diode_SMD:D_SMA", "SS34", "SS34", "C8678", "confirmar"),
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
               "C7519", "confirmar"),
    "2N7002": ("Transistor_FET", "2N7002", "Package_TO_SOT_SMD:SOT-23", "2N7002", "2N7002", "C8545", "confirmar"),
    "NMOS60V": ("Transistor_FET", "Q_NMOS_GSD", "Package_TO_SOT_SMD:SOT-23", "N-MOSFET 60 V 3 A",
                "N-MOSFET ≥60 V ≥3 A SOT-23", "", "elegir"),
    "USBC": ("Connector", "USB_C_Receptacle_USB2.0_16P", "Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12",
             "TYPE-C-31-M-12", "TYPE-C-31-M-12", "", "elegir"),
    "SIM": ("Connector", "SIM_Card", "Connector_Card:nanoSIM_GCT_SIM8060-6-0-14-00", "SIM8060-6-0-14-00",
            "SIM8060-6-0-14-00", "", "elegir"),
    "UFL": ("Connector", "Conn_Coaxial", "Connector_Coaxial:U.FL_Hirose_U.FL-R-SMT-1_Vertical", "U.FL-R-SMT-1",
            "U.FL-R-SMT-1(10)", "", "elegir"),
    "IDC2x5": ("Connector_Generic", "Conn_02x05_Odd_Even", "Connector_IDC:IDC-Header_2x05_P2.54mm_Vertical",
               "IDC 2x5", "Caja IDC 2x5 2.54 mm", "", "elegir"),
    "BORNERA2": ("Connector_Generic", "Conn_01x02", "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-3-2-5.08_1x02_P5.08mm_Horizontal",
                 "Bornera 2p 5.08", "MKDS 3/2-5,08", "", "elegir"),
    "BORNERA3": ("Connector_Generic", "Conn_01x03", "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-3-5.08_1x03_P5.08mm_Horizontal",
                 "Bornera 3p 5.08", "MKDS 1,5/3-5,08", "", "elegir"),
    "BORNERA4": ("Connector_Generic", "Conn_01x04", "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-3-4-5.08_1x04_P5.08mm_Horizontal",
                 "Bornera 4p 5.08", "MKDS 3/4-5,08", "", "elegir"),
    "JST4": ("Connector_Generic", "Conn_01x04", "Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal",
             "JST-SH 4p", "SM04B-SRSS-TB", "", "elegir"),
    "PIN1x4": ("Connector_Generic", "Conn_01x04", "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical",
               "Tira 1x4", "Tira 1x4 2.54 mm", "", "elegir"),
    "PIN1x2": ("Connector_Generic", "Conn_01x02", "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical",
               "Puente 1x2", "Tira 1x2 2.54 mm + jumper", "", "elegir"),
    "PIN2x5": ("Connector_Generic", "Conn_02x05_Odd_Even", "Connector_PinHeader_2.54mm:PinHeader_2x05_P2.54mm_Vertical",
               "Tira 2x5", "Tira 2x5 2.54 mm", "", "elegir"),
    "PULSADOR": ("Switch", "SW_Push", "Button_Switch_SMD:SW_SPST_TL3342", "TL3342", "TL3342F160QG", "", "elegir"),
    "AGUJERO_M4": ("Mechanical", "MountingHole", "MountingHole:MountingHole_4.3mm_M4", "M4", "", "", "elegir"),
    "AGUJERO_M3": ("Mechanical", "MountingHole", "MountingHole:MountingHole_3.2mm_M3", "M3", "", "", "elegir"),
}

# Pasivos: (símbolo, huella por defecto)
PASIVOS = {
    "R": ("Device", "R", "Resistor_SMD:R_0603_1608Metric"),
    "C": ("Device", "C", "Capacitor_SMD:C_0603_1608Metric"),
    "CP": ("Device", "C_Polarized", "Capacitor_SMD:CP_Elec_8x10"),
    "L": ("Device", "L", "Inductor_SMD:L_Bourns_SRP7028A_7.3x6.6mm"),
    "F": ("Device", "Fuse", "Fuse:Fuse_1812_4532Metric"),
    "LED_SMD": ("Device", "LED", "LED_SMD:LED_0603_1608Metric"),
}
# Pasivos del catálogo básico de JLCPCB (0603 salvo que se indique)
LCSC_PASIVOS = {
    ("R", "10k"): "C25804", ("R", "1k"): "C21190", ("R", "100k"): "C25803", ("R", "4.7k"): "C23162",
    ("R", "0"): "C21189", ("C", "100nF"): "C14663", ("C", "1uF"): "C15849",
}


def pieza(clave: str, dnp: bool = False, **campos):
    from skidl import Part

    lib, simbolo, huella, valor, mpn, lcsc, estado = PIEZAS[clave]
    ruta_lib = str(LIB_PROPIA) if lib == "letrero" else lib
    p = Part(ruta_lib, simbolo, footprint=huella, value=valor)
    p.fields.update({"MPN": mpn, "LCSC": lcsc, "Estado LCSC": estado, **campos})
    p.dnp = dnp
    return p


def pasivo(tipo: str, valor: str, huella: str | None = None, dnp: bool = False, nota: str = "", grupo: str = ""):
    from skidl import Part

    lib, simbolo, huella_defecto = PASIVOS[tipo]
    p = Part(lib, simbolo, footprint=huella or huella_defecto, value=valor)
    lcsc = LCSC_PASIVOS.get((tipo, valor), "") if huella is None else ""
    p.fields.update({"MPN": "", "LCSC": lcsc, "Estado LCSC": "confirmar" if lcsc else "elegir", "Nota": nota})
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
