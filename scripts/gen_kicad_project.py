#!/usr/bin/env python3
from pathlib import Path
import uuid
ROOT=Path(__file__).resolve().parent.parent
K=ROOT/'kicad'
NAME='MotraCAM-CARRIER-V1.1'
ROOT_UUID=str(uuid.uuid5(uuid.NAMESPACE_URL,'motracam-root-v1.1'))
sheets=[
 ('01_POWER','01_POWER.kicad_sch','20V RJ45 input -> F1/SMBJ24A/ideal diode -> TPS54360 5V_CM0 -> 3V3_MCU(LT3010 80V) & 3V3_SENSOR(TPS7A2033); power-good gating.'),
 ('02_CM0','02_CM0.kicad_sch','CM0_132 pin symbol/footprint, decoupling, GLOBAL_EN/RUN_PG/nRPI_BOOT, GPIO_VREF/SD_VREF, USB-C data, SWD.'),
 ('03_CAMERA','03_CAMERA.kicad_sch','LT-9281-V2.0 FPC15 + CTRL5, 3V3_SENSOR, I2C isolation (ISO1540), FSIN/STROBE/SHUTTER safe buffers.'),
 ('04_UART_RS485','04_UART_RS485.kicad_sch','THVD1452D 3V3 8N2, 120R termination DNP/select, UART MUX (RX always MCU, TX MCU/CM0).'),
 ('05_IR_SYNC','05_IR_SYNC.kicad_sch','J4 IR 4-pin (20V_IR/IGND/IR_STROBE/EN_DBG), STROBE/FSIN/EN_DBG protection and test points.'),
 ('06_MECH_IO','06_MECH_IO.kicad_sch','Board outline 65x65 assumption, 4x M3, RJ45/USB-C/LED, test points and chassis/shield.'),
]
# child sheets
for i,(name,fn,desc) in enumerate(sheets):
    uid=str(uuid.uuid5(uuid.NAMESPACE_URL,'motracam-sheet-'+name))
    txt=f'''\t(text "SHEET PLACEHOLDER: {name}\\n{desc}\\nStatus: schematic skeleton created 2026-12-29; components/wires to be added in next stage." (at 20 30 0) (effects (font (size 2.0 2.0)) (justify left top)))
'''
    content=f'''(kicad_sch
\t(version 20250114)
\t(generator "eeschema")
\t(generator_version "9.0")
\t(uuid "{uid}")
\t(paper "A3")
\t(title_block
\t\t(title "MotraCAM-CARRIER V1.1 {name}")
\t\t(date "2026-12-29")
\t\t(rev "V1.1-r4-draft")
\t\t(company "MotraSystem")
\t\t(comment 1 "CM0 CM0000000 + LT-9281-V2.0 + THVD1452; cold-plug only; no hot-plug.")
\t)
\t(lib_symbols)
{txt}\t(embedded_fonts no)
)
'''
    (K/fn).write_text(content,encoding='utf-8')
# root
sheet_blocks=[]
for i,(name,fn,desc) in enumerate(sheets):
    col=i%3; row=i//3
    x=25.4+col*120; y=35+row*90
    uid=str(uuid.uuid5(uuid.NAMESPACE_URL,'motracam-sheet-'+name))
    sheet_blocks.append(f'''\t(sheet
\t\t(at {x:.2f} {y:.2f}) (size 100.00 55.00)
\t\t(exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)
\t\t(stroke (width 0.1524) (type solid)) (fill (color 0 0 0 0))
\t\t(uuid "{uid}")
\t\t(property "Sheetname" "{name}" (at {x:.2f} {y-0.8:.2f} 0) (effects (font (size 1.524 1.524)) (justify left bottom)))
\t\t(property "Sheetfile" "{fn}" (at {x:.2f} {y+55.8:.2f} 0) (effects (font (size 1.524 1.524)) (justify left top)))
\t\t(instances (project "{NAME}" (path "/{ROOT_UUID}" (page "{i+2}"))))
\t)
''')
root=f'''(kicad_sch
\t(version 20250114)
\t(generator "eeschema")
\t(generator_version "9.0")
\t(uuid "{ROOT_UUID}")
\t(paper "A2")
\t(title_block
\t\t(title "MotraCAM-CARRIER V1.1 — Hierarchical Skeleton")
\t\t(date "2026-12-29")
\t\t(rev "V1.1-r4-draft")
\t\t(company "MotraSystem")
\t\t(comment 1 "CAM-CARRIER for MotraHub-8PORT V4.4 place21; CM0 CM0000000 Lite; cold-plug only.")
\t\t(comment 2 "Official CM0 pinout: RP-009251-DS-3; LT-9281-V2.0 15-pin FPC + 5-pin control.")
\t)
\t(lib_symbols)
\t(text "MotraCAM-CARRIER V1.1 — 层次原理图骨架\\n冻结：MJ45 20V 非标线序、仅冷插拔、CM0 5V 上电前 IO 全部隔离\\n电源树：20V_CAM -> F1/SMBJ24A -> TPS54360(5.0V) -> 5V_CM0 -> TPS7A2033(3V3_SENSOR)\\n                                   -> LT3010(3V3_MCU)\\n注：本页仅骨架；器件与连线在后续迭代填入。" (at 25.4 18.0 0) (effects (font (size 1.8 1.8)) (justify left bottom)))
{''.join(sheet_blocks)}\t(sheet_instances
\t\t(path "/" (page "1"))
\t)
\t(embedded_fonts no)
)
'''
(K/f'{NAME}.kicad_sch').write_text(root,encoding='utf-8')
print('wrote schematic skeleton')
