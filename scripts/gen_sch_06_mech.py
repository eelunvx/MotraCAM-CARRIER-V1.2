#!/usr/bin/env python3
from pathlib import Path
import re, uuid
ROOT=Path(__file__).resolve().parent.parent
K=ROOT/'kicad'; NAME='MotraCAM-CARRIER-V1.1'
ROOT_UUID=str(uuid.uuid5(uuid.NAMESPACE_URL,'motracam-root-v1.1'))
SHEET_UUID=str(uuid.uuid5(uuid.NAMESPACE_URL,'motracam-sheet-06_MECH_IO'))

def find_block(s, start):
    depth=0; in_str=False; esc=False
    for i in range(start,len(s)):
        c=s[i]
        if in_str:
            if esc: esc=False
            elif c=='\\': esc=True
            elif c=='"': in_str=False
        else:
            if c=='"': in_str=True
            elif c=='(': depth+=1
            elif c==')':
                depth-=1
                if depth==0: return s[start:i+1]
    raise ValueError('unbalanced')

def top_symbols(path):
    s=Path(path).read_text(); out={}
    for m in re.finditer(r'^\t\(symbol "', s, re.M):
        blk=find_block(s,m.start()+1)
        nm=re.match(r'\(symbol "([^"]+)"',blk).group(1)
        out[nm]=blk
    return out

custom=top_symbols(ROOT/'lib/MotraCAM.kicad_sym')
dev=top_symbols('/home/user/Doubao/chats/38461906057975042/MotraHub-8PORT-V3.0/tools/kicadroot/usr/share/kicad/symbols/Device.kicad_sym')
pwr=top_symbols('/home/user/Doubao/chats/38461906057975042/MotraHub-8PORT-V3.0/tools/kicadroot/usr/share/kicad/symbols/power.kicad_sym')
def prefixed(lib_id, blk):
    return re.sub(r'^\(symbol "[^"]+"', f'(symbol "{lib_id}"', blk, count=1, flags=re.M)
LIB={'MotraCAM:'+k:prefixed('MotraCAM:'+k,v) for k,v in custom.items()}
for k in ['R','C','L','D','Fuse']: LIB['Device:'+k]=prefixed('Device:'+k,dev[k])
LIB['power:PWR_FLAG']=prefixed('power:PWR_FLAG',pwr['PWR_FLAG']).replace('PWR_FLAG_0_0','PWR_FLAG_1_1')

def pin_map(block):
    # returns unit -> list of (number, x, y, angle)
    out={}
    # sub-symbols
    for m in re.finditer(r'\t\t\(symbol "[^"]+?_(\d+)_\d+"', block):
        sub_start=m.start()+1; sub=find_block(block,sub_start)
        unit=int(m.group(1))
        for pm in re.finditer(r'\(pin\s+\w+\s+\w+\s*\n?\s*\(at\s+([-\d.]+)\s+([-\d.]+)\s+(\d+)\)[\s\S]*?\(number\s+"([^"]+)"', sub):
            out.setdefault(unit,[]).append((pm.group(4),float(pm.group(1)),float(pm.group(2)),int(pm.group(3))))
    return out
PINS={lib:pin_map(blk) for lib,blk in LIB.items()}
for lib in ['Device:R','Device:C','Device:L','Device:D','Device:Fuse','power:PWR_FLAG']:
    print(lib,PINS[lib])

items=[]
def uid(seed): return str(uuid.uuid5(uuid.NAMESPACE_URL,'motracam-06-'+seed))
def wire(x1,y1,x2,y2):
    items.append(f'\t(wire (pts (xy {x1:.2f} {y1:.2f}) (xy {x2:.2f} {y2:.2f})) (stroke (width 0) (type default)) (uuid "{uid(f"w-{x1:.2f}-{y1:.2f}-{x2:.2f}-{y2:.2f}")}"))')
def glabel(net,x,y,angle=0,justify='left'):
    items.append(f'''\t(global_label "{net}" (shape passive) (at {x:.2f} {y:.2f} {angle}) (fields_autoplaced yes)
\t\t(effects (font (size 1.1 1.1)) (justify {justify})) (uuid "{uid(f"l-{net}-{x:.2f}-{y:.2f}")}")
\t\t(property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {x:.2f} {y:.2f} 0) (effects (font (size 1.27 1.27)) (justify {justify}) (hide yes)))
\t)''')
def noconn(x,y):
    items.append(f'\t(no_connect (at {x:.2f} {y:.2f}) (uuid "{uid(f"nc-{x:.2f}-{y:.2f}-{len(items)}")}"))')
def text(s,x,y,size=1.8):
    items.append(f'\t(text "{s}" (at {x:.2f} {y:.2f} 0) (effects (font (size {size} {size})) (justify left bottom)) (uuid "{uid(f"t-{x}-{y}-{len(items)}")}"))')

placed=[]
def place(lib, ref, val, x, y, nets, footprint=None, unit=1):
    nets={str(k):v for k,v in nets.items()}
    x=round(x/1.27)*1.27; y=round(y/1.27)*1.27
    blk=LIB[lib]; pins=PINS[lib].get(unit,[]) or PINS[lib].get(0,[])
    if not pins: raise ValueError(f'no pins {lib} unit {unit}')
    plist=''.join(f'\t\t(pin "{num}" (uuid "{uid(f"pin-{ref}-{num}")}"))\n' for num,_,_,_ in pins)
    props=[('Reference',ref,x,y-3),('Value',val,x,y+3),('Footprint',footprint or '',x,y),('Datasheet','',x,y)]
    prop_s=''
    for k,v,px,py in props:
        hide=' (hide yes)' if k in ('Footprint','Datasheet') else ''
        prop_s+=f'\t\t(property "{k}" "{v}" (at {px:.2f} {py:.2f} 0){hide} (effects (font (size 1.0 1.0))))\n'
    items.append(f'''\t(symbol
\t\t(lib_id "{lib}") (at {x:.2f} {y:.2f} 0) (unit {unit})
\t\t(exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)
\t\t(uuid "{uid(f"sym-{ref}-{unit}")}")
{prop_s}{plist}\t\t(instances (project "{NAME}" (path "/{ROOT_UUID}/{SHEET_UUID}" (reference "{ref}") (unit {unit}))))
\t)''')
    placed.append((ref,x,y))
    for num,px,py,ang in pins:
        ax=x+px; ay=y-py
        net=nets.get(num,'')
        if net=='NC' or net is None:
            noconn(ax,ay); continue
        if net.startswith('~'):  # no connect with custom
            noconn(ax,ay); continue
        if ang==0:  # left
            ex,ey=ax-2.54,ay; glabel(net,ex,ey,0,'right')
        elif ang==180: # right
            ex,ey=ax+2.54,ay; glabel(net,ex,ey,0,'left')
        elif ang==270: # top
            ex,ey=ax,ay-2.54; glabel(net,ex,ey,90,'right')
        elif ang==90: # bottom
            ex,ey=ax,ay+2.54; glabel(net,ex,ey,270,'right')
        else:
            raise ValueError(f'angle {ang}')
        wire(ax,ay,ex,ey)

def pwrflag(net,x,y):
    x=round(x/1.27)*1.27; y=round(y/1.27)*1.27
    ref='#FLG'+str(len(placed)); placed.append((ref,x,y))
    items.append(f'''\t(symbol
\t\t(lib_id "power:PWR_FLAG") (at {x:.2f} {y:.2f} 0) (unit 1)
\t\t(exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)
\t\t(uuid "{uid('sym-'+ref)}")
\t\t(property "Reference" "{ref}" (at {x:.2f} {y-2:.2f} 0) (effects (font (size 1.0 1.0))))
\t\t(property "Value" "PWR_FLAG" (at {x:.2f} {y+2:.2f} 0) (effects (font (size 1.0 1.0))))
\t\t(property "Footprint" "" (at {x:.2f} {y:.2f} 0) (hide yes) (effects (font (size 1.0 1.0))))
\t\t(property "Datasheet" "" (at {x:.2f} {y:.2f} 0) (hide yes) (effects (font (size 1.0 1.0))))
\t\t(pin "1" (uuid "{uid('pin-'+ref)}"))
\t\t(instances (project "{NAME}" (path "/{ROOT_UUID}/{SHEET_UUID}" (reference "{ref}") (unit 1))))
\t)''')
    wire(x,y,x+2.54,y); glabel(net,x+2.54,y,0,'left')

LIB['Device:LED']=prefixed('Device:LED',dev['LED']); PINS['Device:LED']=pin_map(LIB['Device:LED'])
text('06_MECH_IO — STM32G030F6P6 (TSSOP-20) housekeeping MCU, SWD/testpoints, status LED, chassis ground tie, mechanical notes',30,28,2.0)
text('PA0 is OPEN-DRAIN boot control for CM0 nRPIBOOT; never drive it high before 5V_CM0 is valid. STM32 role: UART mux select (PA4), FSIN (PA5), SHUTTER (PA6), EN_DBG (PA7), USART1 TX/RX (PA9/PA10), I2C1 SCL/SDA (PB8/PB9), SWD (PA13/PA14). Pin1/2/15/16/17/20 share bonded pads — do not configure conflicting alternate functions.',30,38,1.3)

place('MotraCAM:STM32G030F6P6','U14','STM32G030F6P6 (TSSOP-20)',170,210,
      {'1':'I2C_SCL_MCU','2':'I2C_SDA_MCU','3':'NC','4':'3V3_MCU','5':'GND','6':'NRST_MCU','7':'CM0_nRPIBOOT','8':'NC','9':'NC','10':'NC',
       '11':'UART_MUX_SEL','12':'FSIN_MCU','13':'SHUTTER_MCU','14':'EN_DBG','15':'NC','16':'UART_MCU_TX','17':'UART_MCU_RX','18':'SWDIO','19':'SWCLK_BOOT0','20':'NC'},
      'Package_SO:TSSOP-20_4.4x6.5mm_P0.65mm')

place('Device:R','R43','10k NRST pullup',330,100,{'1':'NRST_MCU','2':'3V3_MCU'},'Resistor_SMD:R_0603_1608Metric')
place('Device:C','C33','100nF NRST',400,100,{'1':'NRST_MCU','2':'GND'},'Capacitor_SMD:C_0603_1608Metric')
place('Device:R','R44','10k BOOT0 pulldown',330,180,{'1':'SWCLK_BOOT0','2':'GND'},'Resistor_SMD:R_0603_1608Metric')
place('Device:C','C34','1uF/10V VDD',400,180,{'1':'3V3_MCU','2':'GND'},'Capacitor_SMD:C_0603_1608Metric')
place('Device:C','C35','100nF VDD',460,180,{'1':'3V3_MCU','2':'GND'},'Capacitor_SMD:C_0603_1608Metric')

place('Device:LED','LED1','STATUS (active low)',520,110,{'1':'LED_nACT','2':'LED_A'},'LED_SMD:LED_0603_1608Metric')
place('Device:R','R45','1k LED',520,180,{'1':'3V3_MCU','2':'LED_A'},'Resistor_SMD:R_0603_1608Metric')

place('Device:R','R42','1M chassis bleed',620,110,{'1':'CHASSIS_GND','2':'GND'},'Resistor_SMD:R_0603_1608Metric')
place('Device:C','C36','1nF/100V chassis RF',690,110,{'1':'CHASSIS_GND','2':'GND'},'Capacitor_SMD:C_0805_2012Metric')

place('MotraCAM:TP','TP24','SWDIO',520,300,{'1':'SWDIO'},'TestPoint:TestPoint_Pad_D1.0mm')
place('MotraCAM:TP','TP25','SWCLK_BOOT0',590,300,{'1':'SWCLK_BOOT0'},'TestPoint:TestPoint_Pad_D1.0mm')
place('MotraCAM:TP','TP26','NRST_MCU',660,300,{'1':'NRST_MCU'},'TestPoint:TestPoint_Pad_D1.0mm')
place('MotraCAM:TP','TP27','3V3_MCU',520,360,{'1':'3V3_MCU'},'TestPoint:TestPoint_Pad_D1.0mm')
place('MotraCAM:TP','TP28','GND',590,360,{'1':'GND'},'TestPoint:TestPoint_Pad_D1.0mm')
place('MotraCAM:TP','TP29','LED_nACT',660,360,{'1':'LED_nACT'},'TestPoint:TestPoint_Pad_D1.0mm')

text('MECHANICAL (assumed, NOT frozen): board 65x65 mm, 4x M3 mounting holes near corners, RJ45 at top edge, USB-C accessible edge; verify against enclosure / camera module before PCB release.',30,500,1.3)
text('CHASSIS: RJ45 shield and USB-C shell tie to CHASSIS_GND; single-point 1M + 1nF to GND. Keep LED_nACT open-drain from CM0 pin118; LED lights when CM0 drives low.',30,512,1.3)
text('SWD: no dedicated connector footprint yet — TP24/25/26 + 3V3/GND testpoints; add 6-pin SWD header in schematic freeze if pogo fixture not used.',30,524,1.3)

libtext=''.join(LIB[k]+'\n' for k in sorted(LIB))
out=f'''(kicad_sch (version 20230121) (generator eeschema)
  (uuid "{SHEET_UUID}")
  (paper "A1")
  (title_block (title "MotraCAM-CARRIER V1.1 — 06_MECH_IO") (rev "V1.1") (company "unvx.cn"))
  (lib_symbols
{libtext}  )
{chr(10).join(items)}
  (embedded_fonts no)
)
'''
(K/'06_MECH_IO.kicad_sch').write_text(out,encoding='utf-8')
print('wrote 06_MECH_IO symbols',len([x for x in placed if not x[0].startswith('#')]))
