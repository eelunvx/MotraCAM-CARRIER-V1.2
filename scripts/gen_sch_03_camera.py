#!/usr/bin/env python3
from pathlib import Path
import re, uuid
ROOT=Path(__file__).resolve().parent.parent
K=ROOT/'kicad'; NAME='MotraCAM-CARRIER-V1.1'
ROOT_UUID=str(uuid.uuid5(uuid.NAMESPACE_URL,'motracam-root-v1.1'))
SHEET_UUID=str(uuid.uuid5(uuid.NAMESPACE_URL,'motracam-sheet-03_CAMERA'))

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
def uid(seed): return str(uuid.uuid5(uuid.NAMESPACE_URL,'motracam-03-'+seed))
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

text('03_CAMERA — LT-9281-V2.0 (OV9281) FPC15 + CTRL5; I2C ISO1540 side1=3V3_MCU, side2=3V3_SENSOR; FSIN/SHUTTER buffered by 3V3_SENSOR-powered 1G125',30,28,2.0)
text('J1/J6 footprint & pin order are _PENDING until physical LT-9281-V2.0 module is checked. Do NOT release PCB until pin1/上接下接/CTRL5 order & FSIN/STROBE/SHUTTER levels confirmed.',30,38,1.4)
text('MIPI: LT9281 MCP/MCN(pin7/8)->CSI_CK, MDP2/MDN2(10/11)->CSI_D2, MDP1/MDN1(13/14)->CSI_D1; CM0 CSI D0/D3 unused.',30,47,1.3)

place('MotraCAM:LT9281_FPC15','J1','LT-9281 FPC15 (PENDING)',130,150,
      {'1':'3V3_SENSOR','2':'I2C_SDA_CM0','3':'I2C_SCL_CM0','4':'NC','5':'NC','6':'GND','7':'CSI_CK_P','8':'CSI_CK_N',
       '9':'GND','10':'CSI_D2_P','11':'CSI_D2_N','12':'GND','13':'CSI_D1_P','14':'CSI_D1_N','15':'GND'},
      'MotraCAM:LT9281_FPC15_PENDING')
place('MotraCAM:LT9281_CTRL5','J6','LT-9281 CTRL5 (PENDING)',130,340,
      {'1':'3V3_SENSOR','2':'SHUTTER_SENSOR','3':'STROBE_SENSOR','4':'FSIN_SENSOR','5':'GND'},
      'MotraCAM:LT9281_CTRL5_PENDING')

place('MotraCAM:ISO1540DR','U8','ISO1540DR',340,160,
      {'1':'3V3_MCU','2':'I2C_SDA_MCU','3':'I2C_SCL_MCU','4':'GND','8':'3V3_SENSOR','7':'I2C_SDA_CM0','6':'I2C_SCL_CM0','5':'GND'},
      'Package_SO:SOIC-8_3.9x4.9mm_P1.27mm')
place('Device:R','R25','2.2k I2C SDA pullup',470,90,{'1':'3V3_SENSOR','2':'I2C_SDA_CM0'},'Resistor_SMD:R_0603_1608Metric')
place('Device:R','R26','2.2k I2C SCL pullup',540,90,{'1':'3V3_SENSOR','2':'I2C_SCL_CM0'},'Resistor_SMD:R_0603_1608Metric')
place('Device:R','R27','2.2k MCU SDA pullup',610,90,{'1':'3V3_MCU','2':'I2C_SDA_MCU'},'Resistor_SMD:R_0603_1608Metric')
place('Device:R','R28','2.2k MCU SCL pullup',680,90,{'1':'3V3_MCU','2':'I2C_SCL_MCU'},'Resistor_SMD:R_0603_1608Metric')

place('MotraCAM:SN74LVC1G125DBVR','U11','1G125 FSIN buffer (3V3_SENSOR)',440,260,
      {'1':'GND','2':'FSIN_BUF_IN','3':'GND','5':'3V3_SENSOR','4':'FSIN_SENSOR'},'Package_TO_SOT_SMD:SOT-23-5')
place('Device:R','R29','1k FSIN series',360,260,{'1':'FSIN_MCU','2':'FSIN_BUF_IN'},'Resistor_SMD:R_0603_1608Metric')
place('MotraCAM:SN74LVC1G125DBVR','U12','1G125 SHUTTER buffer (3V3_SENSOR)',440,350,
      {'1':'GND','2':'SHUTTER_BUF_IN','3':'GND','5':'3V3_SENSOR','4':'SHUTTER_SENSOR'},'Package_TO_SOT_SMD:SOT-23-5')
place('Device:R','R30','1k SHUTTER series',360,350,{'1':'SHUTTER_MCU','2':'SHUTTER_BUF_IN'},'Resistor_SMD:R_0603_1608Metric')

place('MotraCAM:BAT54S','U13','BAT54S STROBE clamp',470,440,{'1':'GND','2':'3V3_MCU','3':'STROBE_MCU'},'Package_TO_SOT_SMD:SOT-23')
place('Device:R','R31','1k STROBE series',370,440,{'1':'STROBE_SENSOR','2':'STROBE_MCU'},'Resistor_SMD:R_0603_1608Metric')

place('Device:C','C24','10uF/10V 3V3_SENSOR',620,170,{'1':'3V3_SENSOR','2':'GND'},'Capacitor_SMD:C_0805_2012Metric')
place('Device:C','C25','100nF 3V3_SENSOR FPC',690,170,{'1':'3V3_SENSOR','2':'GND'},'Capacitor_SMD:C_0603_1608Metric')
place('Device:C','C26','100nF ISO1540 VDD2',760,170,{'1':'3V3_SENSOR','2':'GND'},'Capacitor_SMD:C_0603_1608Metric')
place('Device:C','C27','100nF 1G125 decap',620,300,{'1':'3V3_SENSOR','2':'GND'},'Capacitor_SMD:C_0603_1608Metric')
place('Device:C','C28','100nF ISO1540 VDD1',760,300,{'1':'3V3_MCU','2':'GND'},'Capacitor_SMD:C_0603_1608Metric')

place('MotraCAM:TP','TP10','3V3_SENSOR',620,500,{'1':'3V3_SENSOR'},'TestPoint:TestPoint_Pad_D1.0mm')
place('MotraCAM:TP','TP11','I2C_SDA_CM0',680,500,{'1':'I2C_SDA_CM0'},'TestPoint:TestPoint_Pad_D1.0mm')
place('MotraCAM:TP','TP12','I2C_SCL_CM0',740,500,{'1':'I2C_SCL_CM0'},'TestPoint:TestPoint_Pad_D1.0mm')
place('MotraCAM:TP','TP13','FSIN_SENSOR',620,550,{'1':'FSIN_SENSOR'},'TestPoint:TestPoint_Pad_D1.0mm')
place('MotraCAM:TP','TP14','STROBE_MCU',680,550,{'1':'STROBE_MCU'},'TestPoint:TestPoint_Pad_D1.0mm')
place('MotraCAM:TP','TP15','SHUTTER_SENSOR',740,550,{'1':'SHUTTER_SENSOR'},'TestPoint:TestPoint_Pad_D1.0mm')

text('SAFETY: I2C remains isolated when 3V3_SENSOR/5V_CM0 is off; U11/U12 are powered by 3V3_SENSOR so their outputs are high-Z until sensor rail valid. Firmware must hold FSIN/SHUTTER_MCU low at boot.',30,565,1.3)
text('PENDING: LT-9281 3V3 current, module I2C pullups, FSIN/STROBE/SHUTTER levels & direction; confirm before releasing J1/J6 footprints.',30,575,1.3)

libtext=''.join(LIB[k]+'\n' for k in sorted(LIB))
out=f"""(kicad_sch (version 20230121) (generator eeschema)
  (uuid "{SHEET_UUID}")
  (paper "A1")
  (title_block (title "MotraCAM-CARRIER V1.1 — 03_CAMERA") (rev "V1.1") (company "unvx.cn"))
  (lib_symbols
{libtext}  )
{chr(10).join(items)}
  (embedded_fonts no)
)
"""
(K/'03_CAMERA.kicad_sch').write_text(out,encoding='utf-8')
print('wrote 03_CAMERA symbols',len([x for x in placed if not x[0].startswith('#')]))
