#!/usr/bin/env python3
"""Generate MotraCAM custom KiCad 9 symbols and the CM0 132-pin footprint.

Source of truth for CM0 pinout: reference/cm0_pinout_official.csv
Official mechanical dimensions: RP-009251-DS-3-cm0-datasheet.pdf Fig. 2/3.
"""
from pathlib import Path
import csv, uuid

ROOT = Path(__file__).resolve().parent.parent
LIB = ROOT / "lib"
SYM = LIB / "MotraCAM.kicad_sym"
FP = LIB / "MotraCAM.pretty" / "CM0_132_LCC_39x33mm_P1.0mm.kicad_mod"

def esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace('"', '\\"')

def clean_signal(s: str) -> str:
    for suffix in (" (Input)", " (Output)", " (Bidirectional)", " (Open collector)", " (Power)"):
        s = s.replace(suffix, "")
    return s.strip()

def sym_header(name: str, ref: str, value: str, footprint: str = "", datasheet: str = "") -> str:
    return f'''\t(symbol "{esc(name)}"
\t\t(pin_names (offset 0.762))
\t\t(exclude_from_sim no) (in_bom yes) (on_board yes)
\t\t(property "Reference" "{esc(ref)}" (at 0 0 0) (effects (font (size 1.27 1.27))))
\t\t(property "Value" "{esc(value)}" (at 0 -2.54 0) (effects (font (size 1.27 1.27))))
\t\t(property "Footprint" "{esc(footprint)}" (at 0 0 0) (hide yes) (effects (font (size 1.27 1.27))))
\t\t(property "Datasheet" "{esc(datasheet)}" (at 0 0 0) (hide yes) (effects (font (size 1.27 1.27))))
'''

def pin(num: str, name: str, x: float, y: float, side: str = "left", etype: str = "passive") -> str:
    at_x = x - 2.54 if side == "left" else x + 2.54
    angle = 0 if side == "left" else 180
    return (f'\t\t\t\t(pin {etype} line (at {at_x:.2f} {y:.2f} {angle}) (length 2.54) '
            f'(name "{esc(name)}" (effects (font (size 1.0 1.0)))) '
            f'(number "{esc(num)}" (effects (font (size 1.0 1.0)))))\n')

def unit_block(name: str, unit: int, width: float, height: float, pins: list, side_left: bool = True) -> str:
    top = height / 2
    bottom = -height / 2
    out = [f'\t\t(symbol "{esc(name)}_{unit}_1"\n',
           f'\t\t\t(rectangle (start {-width/2:.2f} {top:.2f}) (end {width/2:.2f} {bottom:.2f}) '
           f'(stroke (width 0.254) (type default)) (fill (type background)))\n']
    for p in pins:
        out.append(pin(*p))
    out.append("\t\t)\n")
    return "".join(out)

# ---------------- CM0 ----------------
rows = []
with open(ROOT / "reference" / "cm0_pinout_official.csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        rows.append((int(r["pin"]), clean_signal(r["signal"])))
assert len(rows) == 132 and [r[0] for r in rows] == list(range(1, 133))

def etype(sig: str) -> str:
    # ERC: CM0 module pins modelled passive (official pin direction table kept in docs)
    return "passive"

units = {
    1: [r for r in rows if r[1] in ("GND", "5V", "CM0_3.3V", "CM0_1.8V", "GLOBAL_EN", "RUN_PG", "GPIO_VREF", "nRPI_BOOT", "SD_VREF")],
    2: [r for r in rows if r[0] in set(list(range(2, 41, 1)) + [70, 71]) and r[1] not in ("GND", "5V", "CM0_3.3V", "CM0_1.8V")],
    3: [r for r in rows if 42 <= r[0] <= 60 and r[1] not in ("GND", "5V", "CM0_3.3V", "CM0_1.8V")],
    4: [r for r in rows if 72 <= r[0] <= 118 and r[1] not in ("GND", "5V", "CM0_3.3V", "CM0_1.8V") or 123 <= r[0] <= 132 and r[1] not in ("GND", "5V", "CM0_3.3V", "CM0_1.8V")],
}
used = [p for u in units.values() for p, _ in u]
assert sorted(used) == list(range(1, 133)), (len(used), sorted(set(range(1,133))-set(used)))

cm0 = sym_header("CM0_132", "U", "CM0_132", "MotraCAM:CM0_132_LCC_39x33mm_P1.0mm",
                 "https://pip-assets.raspberrypi.com/categories/1286-raspberry-pi-compute-module-zero/documents/RP-009251-DS-3-cm0-datasheet.pdf")
for unum, plist in units.items():
    # 33 pins per column max -> body height (n+1)*2.54
    width = 25.4
    height = (len(plist) + 1) * 2.54
    y = height / 2 - 2.54
    p_out = []
    for n, sig in plist:
        p_out.append((str(n), sig, -width/2, y))
        y -= 2.54
    cm0 += f'\t\t(symbol "CM0_132_{unum}_1"\n'
    cm0 += f'\t\t\t(rectangle (start {-width/2:.2f} {height/2:.2f}) (end {width/2:.2f} {-height/2:.2f}) (stroke (width 0.254) (type default)) (fill (type background)))\n'
    for n, sig, x, yy in p_out:
        cm0 += "\t\t\t" + pin(n, sig, x, yy, "left", etype(sig))
    cm0 += "\t\t)\n"
cm0 += "\t)\n"

# ---------------- LT-9281 ----------------
lt_pins = [
    ("1", "3V3", "passive"), ("2", "SDA", "bidirectional"), ("3", "SCL", "bidirectional"),
    ("4", "NC", "no_connect"), ("5", "NC", "no_connect"), ("6", "GND", "passive"),
    ("7", "MCP", "passive"), ("8", "MCN", "passive"), ("9", "GND", "passive"),
    ("10", "MDP2", "passive"), ("11", "MDN2", "passive"), ("12", "GND", "passive"),
    ("13", "MDP1", "passive"), ("14", "MDN1", "passive"), ("15", "GND", "passive"),
]
h = (len(lt_pins) + 1) * 2.54
lt = sym_header("LT9281_FPC15", "J", "LT9281_FPC15", "MotraCAM:LT9281_FPC15_PENDING", "LT-9281-V2.0 pin drawing")
lt += f'\t\t(symbol "LT9281_FPC15_1_1"\n\t\t\t(rectangle (start -15.24 {h/2:.2f}) (end 15.24 {-h/2:.2f}) (stroke (width 0.254) (type default)) (fill (type background)))\n'
y = h/2 - 2.54
for n, sig, et in lt_pins:
    lt += "\t\t\t" + pin(n, sig, -15.24, y, "left", et); y -= 2.54
lt += "\t\t)\n\t)\n"

ctrl_pins = [("1", "3V3", "passive"), ("2", "SHUTTER", "input"), ("3", "STROBE", "output"),
             ("4", "FSIN", "input"), ("5", "GND", "passive")]
h5 = (len(ctrl_pins) + 1) * 2.54
ctrl = sym_header("LT9281_CTRL5", "J", "LT9281_CTRL5", "MotraCAM:LT9281_CTRL5_PENDING", "LT-9281-V2.0 top control header")
ctrl += f'\t\t(symbol "LT9281_CTRL5_1_1"\n\t\t\t(rectangle (start -15.24 {h5/2:.2f}) (end 15.24 {-h5/2:.2f}) (stroke (width 0.254) (type default)) (fill (type background)))\n'
y = h5/2 - 2.54
for n, sig, et in ctrl_pins:
    ctrl += "\t\t\t" + pin(n, sig, -15.24, y, "left", et); y -= 2.54
ctrl += "\t\t)\n\t)\n"

# ---------------- RJ45 CAM ----------------
rj_pins = [(str(i), str(i), "passive") for i in range(1, 9)] + [("S1", "SH", "passive")]
h9 = (len(rj_pins) + 1) * 2.54
rj = sym_header("RJ45_CAM", "J", "RJ45_CAM", "MotraCAM:RJ45_Amphenol_RJHSE5380", "Hub place21 RJ45 interface")
rj += f'\t\t(symbol "RJ45_CAM_1_1"\n\t\t\t(rectangle (start -15.24 {h9/2:.2f}) (end 15.24 {-h9/2:.2f}) (stroke (width 0.254) (type default)) (fill (type background)))\n'
y = h9/2 - 2.54
for n, sig, et in rj_pins:
    rj += "\t\t\t" + pin(n, sig, -15.24, y, "left", et); y -= 2.54
rj += "\t\t)\n\t)\n"

# ---------------- IR 4-pin ----------------
ir_pins = [("1", "20V_IR", "passive"), ("2", "IGND", "passive"), ("3", "IR_STROBE", "output"), ("4", "EN_DBG", "input")]
h4 = (len(ir_pins) + 1) * 2.54
ir = sym_header("IR_HEADER4", "J", "IR_HEADER4", "MotraCAM:PinHeader_1x04_P2.54mm_Vertical", "IR-RING interface")
ir += f'\t\t(symbol "IR_HEADER4_1_1"\n\t\t\t(rectangle (start -15.24 {h4/2:.2f}) (end 15.24 {-h4/2:.2f}) (stroke (width 0.254) (type default)) (fill (type background)))\n'
y = h4/2 - 2.54
for n, sig, et in ir_pins:
    ir += "\t\t\t" + pin(n, sig, -15.24, y, "left", et); y -= 2.54
ir += "\t\t)\n\t)\n"


# ---------------- additional power symbols ----------------
def make_ic(name, ref, value, footprint, left, right, width=20.32):
    n = max(len(left), len(right))
    h = (n + 1) * 2.54
    out = sym_header(name, ref, value, footprint, "")
    out += f'\t\t(symbol "{name}_1_1"\n'
    out += f'\t\t\t(rectangle (start {-width/2:.2f} {h/2:.2f}) (end {width/2:.2f} {-h/2:.2f}) (stroke (width 0.254) (type default)) (fill (type background)))\n'
    y = h/2 - 2.54
    for num, sig, et in left:
        out += "\t\t\t" + pin(str(num), sig, -width/2, y, "left", et); y -= 2.54
    y = h/2 - 2.54
    for num, sig, et in right:
        out += "\t\t\t" + pin(str(num), sig, width/2, y, "right", et); y -= 2.54
    out += "\t\t)\n\t)\n"
    return out

tps54360 = make_ic("TPS54360", "U", "TPS54360DDAR", "Package_SO:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.29x3mm",
    [(1,"BOOT","passive"),(2,"VIN","passive"),(3,"EN","passive"),(4,"RT/CLK","passive"),(5,"FB","passive")],
    [(6,"COMP","passive"),(7,"GND","passive"),(8,"SW","passive"),(9,"EP","passive")])
lt3012 = make_ic("LT3012B", "U", "LT3012B", "Package_SO:TSSOP-16-1EP_4.4x5mm_P0.65mm_EP3x3mm",
    [(1,"GND","passive"),(2,"NC","passive"),(3,"OUT","passive"),(4,"OUT","passive"),(5,"ADJ","passive"),(6,"GND","passive"),(7,"NC","passive"),(8,"GND","passive"),(9,"GND","passive")],
    [(10,"NC","passive"),(11,"SHDN","passive"),(12,"NC","passive"),(13,"IN","passive"),(14,"IN","passive"),(15,"NC","passive"),(16,"GND","passive"),(17,"EP","passive")])
tps25947 = make_ic("TPS259474", "U", "TPS259474LRPWR", "Package_DFN_QFN:Texas_RPU0010A_VQFN-HR-10_2x2mm_P0.5mm",
    [(1,"EN/UVLO","passive"),(2,"OVLO","passive"),(3,"PG","passive"),(4,"PGTH","passive"),(5,"IN","passive")],
    [(6,"OUT","passive"),(7,"DVDT","passive"),(8,"GND","passive"),(9,"ILM","passive"),(10,"ITIMER","passive")])
tps7a2033 = make_ic("TPS7A2033", "U", "TPS7A2033PDBVR", "Package_TO_SOT_SMD:SOT-23-5",
    [(1,"IN","passive"),(2,"GND","passive"),(3,"EN","passive")],
    [(4,"NC","passive"),(5,"OUT","passive")])
tp = sym_header("TP", "TP", "TP", "TestPoint:TestPoint_Pad_D1.0mm", "")
tp += '\t\t(symbol "TP_1_1"\n\t\t\t(circle (center 0 0) (radius 1.016) (stroke (width 0.254) (type default)) (fill (type none)))\n'
tp += "\t\t\t" + pin("1", "1", 0, 0, "left", "passive")
tp += "\t\t)\n\t)\n"

def make_usbc():
    left=[('A1','GND','passive'),('A4','VBUS','passive'),('A5','CC1','passive'),('A6','USB_DP','passive'),('A7','USB_DN','passive'),('A8','SBU1','passive'),('A9','VBUS','passive'),('A12','GND','passive')]
    right=[('B1','GND','passive'),('B4','VBUS','passive'),('B5','CC2','passive'),('B6','USB_DP','passive'),('B7','USB_DN','passive'),('B8','SBU2','passive'),('B9','VBUS','passive'),('B12','GND','passive'),('S1','SHIELD','passive')]
    return make_ic("USB_C_16P","J","USB-C 16P (data only)","MotraCAM:USB_C_Receptacle_HRO_TYPE-C-31-M-12",left,right,25.4)
usbc = make_usbc()

iso = make_ic("ISO1540DR","U","ISO1540DR bidirectional I2C isolator","Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
    [("1","VDD1","passive"),("2","SDA1","bidirectional"),("3","SCL1","bidirectional"),("4","GND1","passive")],
    [("8","VDD2","passive"),("7","SDA2","bidirectional"),("6","SCL2","bidirectional"),("5","GND2","passive")],20.32)
g125 = make_ic("SN74LVC1G125DBVR","U","SN74LVC1G125DBVR 3-state buffer","Package_TO_SOT_SMD:SOT-23-5",
    [("1","OE#","input"),("2","A","input"),("3","GND","passive")],
    [("5","VCC","passive"),("4","Y","output")],15.24)
g3157 = make_ic("SN74LVC1G3157DBVR","U","SN74LVC1G3157DBVR 2:1 analog mux","Package_TO_SOT_SMD:SOT-23-6",
    [("1","SEL","input"),("2","B1","bidirectional"),("3","GND","passive")],
    [("6","VCC","passive"),("5","COM","bidirectional"),("4","B2","bidirectional")],15.24)
bat54s = make_ic("BAT54S","D","BAT54S dual series Schottky","Package_TO_SOT_SMD:SOT-23",
    [("1","A1","passive"),("2","K2","passive")],
    [("3","COM","passive")],12.7)
thvd = make_ic("THVD1452D","U","THVD1452D full-duplex RS-422 (SOIC-14)","Package_SO:SOIC-14_3.9x8.7mm_P1.27mm",
    [("1","NC1","no_connect"),("2","R","output"),("3","RE#","input"),("4","DE","input"),("5","D","input"),("6","GND1","passive"),("7","GND2","passive")],
    [("14","VCC2","passive"),("13","VCC1","passive"),("12","A","passive"),("11","B","passive"),("10","Z","passive"),("9","Y","passive"),("8","NC8","no_connect")],25.4)
stm32 = make_ic("STM32G030F6P6","U","STM32G030F6P6 (TSSOP-20)","Package_SO:TSSOP-20_4.4x6.5mm_P0.65mm",
    [("1","PB8/PB7","bidirectional"),("2","PB9/PC14","bidirectional"),("3","PC15","bidirectional"),("4","VDD","passive"),("5","VSS","passive"),("6","NRST","input"),("7","PA0","bidirectional"),("8","PA1","bidirectional"),("9","PA2","bidirectional"),("10","PA3","bidirectional")],
    [("20","PB6/PB5/PB4/PB3","bidirectional"),("19","PA15/PA14-BOOT0","bidirectional"),("18","PA13/SWDIO","bidirectional"),("17","PA12/PA10","bidirectional"),("16","PA11/PA9","bidirectional"),("15","PA8/PB2/PB1/PB0","bidirectional"),("14","PA7","bidirectional"),("13","PA6","bidirectional"),("12","PA5","bidirectional"),("11","PA4","bidirectional")],25.4)

SYM.write_text("(kicad_symbol_lib\n\t(version 20241209)\n\t(generator \"motracam_gen\")\n\t(generator_version \"9.0\")\n"
               + cm0 + lt + ctrl + rj + ir + tps54360 + lt3012 + tps25947 + tps7a2033 + tp + usbc + iso + g125 + g3157 + bat54s + thvd + stm32 + ")\n", encoding="utf-8")

# ---------------- CM0 footprint ----------------
def pad_smd(num, x, y, w, h, at_angle=0):
    return (f'\t(pad "{num}" smd roundrect (at {x:.3f} {y:.3f} {at_angle}) (size {w:.3f} {h:.3f}) '
            f'(layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25))\n')

pads = []
# left 1..33: x=-15.5, y=-16..+16
for n in range(1, 34):
    pads.append(pad_smd(n, -19.5, -16.0 + (n - 1) * 1.0, 2.4, 0.6))
# bottom 34..66: y=+16.0, x=-16..+16
for n in range(34, 67):
    pads.append(pad_smd(n, -16.0 + (n - 34) * 1.0, 16.0, 0.6, 2.4))
# right 67..99: x=+15.5, y=+16..-16
for n in range(67, 100):
    pads.append(pad_smd(n, 19.5, 16.0 - (n - 67) * 1.0, 2.4, 0.6))
# top 100..132: y=-16.0, x=+16..-16
for n in range(100, 133):
    pads.append(pad_smd(n, 16.0 - (n - 100) * 1.0, -16.0, 0.6, 2.4))

fp = f'''(footprint "CM0_132_LCC_39x33mm_P1.0mm" (version 20241229) (generator "motracam_gen") (generator_version "9.0")
\t(layer "F.Cu")
\t(descr "Raspberry Pi CM0 132-pin castellated footprint, 39x33 mm, 1.0 mm pitch, 0.6 mm pad width, 2.4 mm pad length. Derived from RP-009251-DS-3 Fig.2/3.")
\t(tags "CM0 RaspberryPi 132-pin castellated")
\t(property "Reference" "U" (at 0 -18.5 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))
\t(property "Value" "CM0_132" (at 0 18.5 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))
\t(property "Datasheet" "https://pip-assets.raspberrypi.com/categories/1286-raspberry-pi-compute-module-zero/documents/RP-009251-DS-3-cm0-datasheet.pdf" (at 0 0 0) (layer "F.Fab") (hide yes) (effects (font (size 1 1) (thickness 0.15))))
\t(attr smd)
\t(fp_line (start -21.0 -17.5) (end 21.0 -17.5) (stroke (width 0.05) (type solid)) (layer "F.CrtYd"))
\t(fp_line (start 21.0 -17.5) (end 21.0 17.5) (stroke (width 0.05) (type solid)) (layer "F.CrtYd"))
\t(fp_line (start 21.0 17.5) (end -21.0 17.5) (stroke (width 0.05) (type solid)) (layer "F.CrtYd"))
\t(fp_line (start -21.0 17.5) (end -21.0 -17.5) (stroke (width 0.05) (type solid)) (layer "F.CrtYd"))
\t(fp_line (start -21.0 -17.5) (end 21.0 -17.5) (stroke (width 0.1) (type solid)) (layer "F.Fab"))
\t(fp_line (start 21.0 -17.5) (end 21.0 17.5) (stroke (width 0.1) (type solid)) (layer "F.Fab"))
\t(fp_line (start 21.0 17.5) (end -21.0 17.5) (stroke (width 0.1) (type solid)) (layer "F.Fab"))
\t(fp_line (start -21.0 17.5) (end -21.0 -17.5) (stroke (width 0.1) (type solid)) (layer "F.Fab"))
\t(fp_line (start -18.5 -16.5) (end -18.5 -18.0) (stroke (width 0.15) (type solid)) (layer "F.SilkS"))
\t(fp_line (start -20.0 -18.0) (end -18.5 -18.0) (stroke (width 0.15) (type solid)) (layer "F.SilkS"))
\t(fp_text user "CM0 39x33 P1.0" (at 0 15.0 0) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))
{''.join(pads)})
'''
FP.write_text(fp, encoding="utf-8")
print("wrote", SYM, "units", {k: len(v) for k, v in units.items()})
print("wrote", FP)