#!/usr/bin/env python3
from pathlib import Path
import re, uuid
ROOT=Path(__file__).resolve().parent.parent
K=ROOT/'kicad'; NAME='MotraCAM-CARRIER-V1.1'
ROOT_UUID=str(uuid.uuid5(uuid.NAMESPACE_URL,'motracam-root-v1.1'))
SHEET_UUID=str(uuid.uuid5(uuid.NAMESPACE_URL,'motracam-sheet-04_UART_RS485'))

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
def uid(seed): return str(uuid.uuid5(uuid.NAMESPACE_URL,'motracam-04-'+seed))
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

text('04_UART_RS485 — THVD1452D full-duplex RS-422 (SOIC-14), 3.3V, 8MBaud/8N2; UART TX mux: STM32 default, CM0 via CM0_3V3-powered 1G125',30,28,2.0)
text('RJ45: pin1/2=CAM_RX_P/N (to Hub TX), pin3/6=CAM_TX_P/N (to Hub RX); 120R terminal only on CAM_RX pair, R32 default DNP/待台架确认.',30,38,1.4)
text('THVD1452D pinout per TI datasheet: 1NC 2R 3RE# 4DE 5D 6GND 7GND 8NC 9Y 10Z 11B 12A 13VCC 14VCC. (docs/06 previously said SOIC-8 — corrected here.)',30,47,1.3)

place('MotraCAM:THVD1452D','U7','THVD1452D (SOIC-14)',180,190,
      {'1':'NC','2':'UART_MCU_RX','3':'GND','4':'3V3_MCU','5':'THVD_DI','6':'GND','7':'GND','8':'NC','9':'CAM_TX_P','10':'CAM_TX_N','11':'CAM_RX_N','12':'CAM_RX_P','13':'3V3_MCU','14':'3V3_MCU'},
      'Package_SO:SOIC-14_3.9x8.7mm_P1.27mm')
place('Device:R','R32','120R 1% DNP (RX terminal)',330,190,{'1':'CAM_RX_P','2':'CAM_RX_N'},'Resistor_SMD:R_0603_1608Metric')
place('Device:C','C29','100nF THVD VCC',420,140,{'1':'3V3_MCU','2':'GND'},'Capacitor_SMD:C_0603_1608Metric')

place('MotraCAM:SN74LVC1G3157DBVR','U9','1G3157 UART TX mux (3V3_MCU)',520,150,
      {'1':'UART_MUX_SEL','2':'UART_MCU_TX','3':'GND','6':'3V3_MCU','5':'THVD_DI','4':'UART_CM0_TX_BUF'},
      'Package_TO_SOT_SMD:SOT-23-6')
place('Device:R','R37','10k SEL pulldown (default MCU)',450,260,{'1':'UART_MUX_SEL','2':'GND'},'Resistor_SMD:R_0603_1608Metric')
place('Device:C','C31','100nF 1G3157 VCC',590,150,{'1':'3V3_MCU','2':'GND'},'Capacitor_SMD:C_0603_1608Metric')

place('MotraCAM:SN74LVC1G125DBVR','U10','1G125 CM0_TX buffer (CM0_3V3)',520,300,
      {'1':'GND','2':'UART_CM0_TX_BUF_IN','3':'GND','5':'CM0_3V3','4':'UART_CM0_TX_BUF'},
      'Package_TO_SOT_SMD:SOT-23-5')
place('Device:R','R36','100R CM0_TX series',430,300,{'1':'UART_CM0_TX','2':'UART_CM0_TX_BUF_IN'},'Resistor_SMD:R_0603_1608Metric')
place('Device:C','C30','100nF 1G125 VCC',600,300,{'1':'CM0_3V3','2':'GND'},'Capacitor_SMD:C_0603_1608Metric')

place('MotraCAM:TP','TP16','CAM_TX_P',330,350,{'1':'CAM_TX_P'},'TestPoint:TestPoint_Pad_D1.0mm')
place('MotraCAM:TP','TP17','CAM_TX_N',400,350,{'1':'CAM_TX_N'},'TestPoint:TestPoint_Pad_D1.0mm')
place('MotraCAM:TP','TP18','UART_MCU_RX',470,350,{'1':'UART_MCU_RX'},'TestPoint:TestPoint_Pad_D1.0mm')
place('MotraCAM:TP','TP19','THVD_DI',540,350,{'1':'THVD_DI'},'TestPoint:TestPoint_Pad_D1.0mm')

place('MotraCAM:SN74LVC1G125DBVR','U15','1G125 CM0_RX isolator (CM0_3V3)',520,420,
      {'1':'GND','2':'UART_MCU_RX','3':'GND','5':'CM0_3V3','4':'UART_CM0_RX'},'Package_TO_SOT_SMD:SOT-23-5')
place('Device:C','C37','100nF U15 VCC',620,420,{'1':'CM0_3V3','2':'GND'},'Capacitor_SMD:C_0603_1608Metric')
place('MotraCAM:TP','TP34','UART_CM0_RX',400,420,{'1':'UART_CM0_RX'},'TestPoint:TestPoint_Pad_D1.0mm')
place('MotraCAM:TP','TP35','UART_MCU_RX',330,420,{'1':'UART_MCU_RX'},'TestPoint:TestPoint_Pad_D1.0mm')
text('RX isolation: THVD_RO/UART_MCU_RX goes directly to STM32 RX; U15 (1G125, CM0_3V3) buffers it to CM0 UART_CM0_RX. U15 output is high-Z when 5V_CM0/CM0_3V3 is off.',30,480,1.3)
text('U7: DE tied 3V3_MCU (driver always enabled), RE# tied GND (receiver always enabled). UART_MUX_SEL low selects B1=UART_MCU_TX; high selects B2=UART_CM0_TX_BUF.',30,520,1.3)
text('U9 is powered by 3V3_MCU; U10 is powered by CM0_3V3 so its output is high-Z when CM0 is off, preventing backfeed into U9. R37 keeps mux on MCU side during reset.',30,532,1.3)
text('PENDING: THVD1452D A/B/Y/Z polarity vs RJ45 pair, 100R vs 120R terminal, 8MBaud eye at 5m Cat5e; confirm on bench.',30,544,1.3)

libtext=''.join(LIB[k]+'\n' for k in sorted(LIB))
out=f'''(kicad_sch (version 20230121) (generator eeschema)
  (uuid "{SHEET_UUID}")
  (paper "A1")
  (title_block (title "MotraCAM-CARRIER V1.1 — 04_UART_RS485") (rev "V1.1") (company "unvx.cn"))
  (lib_symbols
{libtext}  )
{chr(10).join(items)}
  (embedded_fonts no)
)
'''
(K/'04_UART_RS485.kicad_sch').write_text(out,encoding='utf-8')
print('wrote 04_UART_RS485 symbols',len([x for x in placed if not x[0].startswith('#')]))
