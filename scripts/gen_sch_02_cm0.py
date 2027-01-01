#!/usr/bin/env python3
from pathlib import Path
import re, uuid
ROOT=Path(__file__).resolve().parent.parent
K=ROOT/'kicad'; NAME='MotraCAM-CARRIER-V1.1'
ROOT_UUID=str(uuid.uuid5(uuid.NAMESPACE_URL,'motracam-root-v1.1'))
SHEET_UUID=str(uuid.uuid5(uuid.NAMESPACE_URL,'motracam-sheet-02_CM0'))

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
def uid(seed): return str(uuid.uuid5(uuid.NAMESPACE_URL,'motracam-02-'+seed))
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


import csv
rows=[]
with open(ROOT/'reference'/'cm0_pinout_official.csv',encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        sig=r['signal'].strip()
        for suf in (' (Input)',' (Output)',' (Bidirectional)',' (Open collector)',' (Power)'): sig=sig.replace(suf,'')
        rows.append((int(r['pin']),sig.strip()))
sig={n:s for n,s in rows}

def cm0net(n):
    s=sig[n]
    if s=='GND': return 'GND'
    if s=='5V': return '5V_CM0'
    if s=='CM0_3.3V': return 'CM0_3V3'
    if s=='CM0_1.8V': return 'CM0_1V8'
    if s=='GLOBAL_EN': return 'CM0_GLOBAL_EN'
    if s=='RUN_PG': return 'CM0_RUN_PG'
    if s=='GPIO_VREF': return 'CM0_3V3'
    if s=='SD_VREF': return 'CM0_3V3'
    if s=='nRPI_BOOT': return 'CM0_nRPIBOOT'
    if s=='USB_N': return 'USB_DN'
    if s=='USB_P': return 'USB_DP'
    if s=='SDA0': return 'I2C_SDA_CM0'
    if s=='SCL0': return 'I2C_SCL_CM0'
    if s=='CAM_GPIO': return 'CAM_GPIO'
    if s=='MIPI_CSI_1_D2_N' or s=='CSI_D2_N' or s=='CSI1_D2_N': return 'CSI_D2_N'
    if s=='MIPI_CSI_1_D2_P' or s=='CSI_D2_P' or s=='CSI1_D2_P': return 'CSI_D2_P'
    if s=='MIPI_CSI_1_D1_N' or s=='CSI_D1_N' or s=='CSI1_D1_N': return 'CSI_D1_N'
    if s=='MIPI_CSI_1_D1_P' or s=='CSI_D1_P' or s=='CSI1_D1_P': return 'CSI_D1_P'
    if s=='MIPI_CSI_1_CK_N' or s=='CSI_CK_N' or s=='CSI1_CK_N': return 'CSI_CK_N'
    if s=='MIPI_CSI_1_CK_P' or s=='CSI_CK_P' or s=='CSI1_CK_P': return 'CSI_CK_P'
    if s.startswith('SD_'):
        return s  # SD_DAT0/1/2/3, SD_CLK, SD_CMD
    if n==108: return 'UART_CM0_RX'
    if n==110: return 'UART_CM0_TX'
    if n==118: return 'LED_nACT'
    return 'NC'

# print signal names for CSI/SD/USB to verify
for n in [35,36,42,43,44,49,50,52,53,55,56,58,59,108,110,118,124,125,126,127,128,129,130,131]:
    print(n,sig[n],'->',cm0net(n), file=__import__('sys').stderr)

# Need Connector microSD from system lib
conn=top_symbols('/home/user/Doubao/chats/38461906057975042/MotraHub-8PORT-V3.0/tools/kicadroot/usr/share/kicad/symbols/Connector.kicad_sym')
LIB['Connector:Micro_SD_Card_Det2']=prefixed('Connector:Micro_SD_Card_Det2',conn['Micro_SD_Card_Det2']).replace('(pin power_in','(pin passive')
PINS['Connector:Micro_SD_Card_Det2']=pin_map(LIB['Connector:Micro_SD_Card_Det2'])

units={
 1:[n for n,s in rows if s in ('GND','5V','CM0_3.3V','CM0_1.8V','GLOBAL_EN','RUN_PG','GPIO_VREF','nRPI_BOOT','SD_VREF')],
 2:[n for n,s in rows if n in set(list(range(2,41))+[70,71]) and s not in ('GND','5V','CM0_3.3V','CM0_1.8V')],
 3:[n for n,s in rows if 42<=n<=60 and s not in ('GND','5V','CM0_3.3V','CM0_1.8V')],
 4:[n for n,s in rows if ((72<=n<=118) or (123<=n<=132)) and s not in ('GND','5V','CM0_3.3V','CM0_1.8V')],
}
for u,pl in units.items(): assert len(pl)=={1:54,2:28,3:13,4:37}[u],(u,len(pl))

text('CM0 (EDATEC CM0000000) — 5V_CM0 input, 3V3/1V8 outputs, 0.5A/口 budget; COLD-PLUG ONLY',30,28,2.2)
text('POWER-UP: 5V_CM0 (4.75-5.25V) first; then GLOBAL_EN high; 3V3 -> >=1ms -> 1V8. NO pin may be powered before 5V_CM0.',30,40,1.5)
text('nRPI_BOOT must be pulled low within 1ms after 5V rise for USB mass-storage boot; GLOBAL_EN internal 10k pull-up to 5V. GPIO_VREF/SD_VREF tied to CM0_3V3.',30,50,1.5)
place('MotraCAM:CM0_132','U6','EDATEC CM0 (CM0000000)',190,250,{str(n):cm0net(n) for n in units[1]},'MotraCAM:CM0_132_LCC_39x33mm_P1.0mm',1)
place('MotraCAM:CM0_132','U6','EDATEC CM0 (CM0000000)',190,440,{str(n):cm0net(n) for n in units[2]},'MotraCAM:CM0_132_LCC_39x33mm_P1.0mm',2)
place('MotraCAM:CM0_132','U6','EDATEC CM0 (CM0000000)',500,130,{str(n):cm0net(n) for n in units[3]},'MotraCAM:CM0_132_LCC_39x33mm_P1.0mm',3)
place('MotraCAM:CM0_132','U6','EDATEC CM0 (CM0000000)',500,330,{str(n):cm0net(n) for n in units[4]},'MotraCAM:CM0_132_LCC_39x33mm_P1.0mm',4)

# microSD
place('Connector:Micro_SD_Card_Det2','J5','microSD (Hirose DM3AT)',720,115,
      {'1':'SD_DAT2','2':'SD_DAT3','3':'SD_CMD','4':'CM0_3V3','5':'SD_CLK','6':'GND','7':'SD_DAT0','8':'SD_DAT1','9':'NC','10':'NC','11':'CHASSIS_GND'},
      'Connector_Card:microSD_HC_Hirose_DM3AT-SF-PEJM5')

# USB-C data
place('MotraCAM:USB_C_16P','J2','USB-C 16P DATA ONLY',720,300,
      {'A1':'GND','A4':'USB_VBUS','A5':'USB_CC1','A6':'USB_DP','A7':'USB_DN','A8':'NC','A9':'USB_VBUS','A12':'GND',
       'B1':'GND','B4':'USB_VBUS','B5':'USB_CC2','B6':'USB_DP','B7':'USB_DN','B8':'NC','B9':'USB_VBUS','B12':'GND','S1':'CHASSIS_GND'},
      'MotraCAM:USB_C_Receptacle_HRO_TYPE-C-31-M-12')
place('Device:R','R20','5.1k CC1',720,390,{'1':'USB_CC1','2':'GND'},'Resistor_SMD:R_0603_1608Metric')
place('Device:R','R21','5.1k CC2',780,390,{'1':'USB_CC2','2':'GND'},'Resistor_SMD:R_0603_1608Metric')
place('MotraCAM:TP','TP9','USB_VBUS',720,450,{'1':'USB_VBUS'},'TestPoint:TestPoint_Pad_D1.0mm')

# decoupling
place('Device:C','C17','10uF/10V 5V_CM0',640,470,{'1':'5V_CM0','2':'GND'},'Capacitor_SMD:C_0805_2012Metric')
place('Device:C','C18','100nF/16V 5V_CM0',700,470,{'1':'5V_CM0','2':'GND'},'Capacitor_SMD:C_0603_1608Metric')
place('Device:C','C19','10uF/10V CM0_3V3',760,470,{'1':'CM0_3V3','2':'GND'},'Capacitor_SMD:C_0805_2012Metric')
place('Device:C','C20','100nF/16V CM0_3V3',820,470,{'1':'CM0_3V3','2':'GND'},'Capacitor_SMD:C_0603_1608Metric')
place('Device:C','C21','1uF/10V CM0_1V8',640,520,{'1':'CM0_1V8','2':'GND'},'Capacitor_SMD:C_0603_1608Metric')
place('Device:C','C22','100nF/16V CM0_1V8',700,520,{'1':'CM0_1V8','2':'GND'},'Capacitor_SMD:C_0603_1608Metric')
place('Device:C','C23','100nF/16V microSD',760,520,{'1':'CM0_3V3','2':'GND'},'Capacitor_SMD:C_0603_1608Metric')

place('MotraCAM:TP','TP30','CM0_RUN_PG',120,500,{'1':'CM0_RUN_PG'},'TestPoint:TestPoint_Pad_D1.0mm')
place('MotraCAM:TP','TP31','CM0_GLOBAL_EN',190,500,{'1':'CM0_GLOBAL_EN'},'TestPoint:TestPoint_Pad_D1.0mm')
place('MotraCAM:TP','TP32','CM0_nRPIBOOT',260,500,{'1':'CM0_nRPIBOOT'},'TestPoint:TestPoint_Pad_D1.0mm')
place('MotraCAM:TP','TP33','CAM_GPIO',330,500,{'1':'CAM_GPIO'},'TestPoint:TestPoint_Pad_D1.0mm')
place('Device:R','R46','10k nRPIBOOT pullup to CM0_3V3',420,500,{'1':'CM0_3V3','2':'CM0_nRPIBOOT'},'Resistor_SMD:R_0603_1608Metric')
text('nRPIBOOT: R46 10k pulls up to CM0_3V3 (normal SD boot); STM32 PA0 (06_MECH_IO) may pull low via OPEN-DRAIN only. Never drive PA0 high before 5V_CM0/CM0_3V3 is valid.',30,540,1.3)
text('NOTES: all unused CM0 pins marked NC; USB_DP/DN only (data, no VBUS->5V path); microSD on CM0_3V3 so card is unpowered when CM0 off.',30,575,1.4)
text('FSIN/SHUTTER/STROBE/I2C/UART/MIPI nets leave sheet 02 to 03_CAMERA / 04_UART_RS485 / 05_IR_SYNC.',30,585,1.4)

libtext=''.join(LIB[k]+'\n' for k in sorted(LIB))
out=f'''(kicad_sch (version 20230121) (generator eeschema)
  (uuid "{SHEET_UUID}")
  (paper "A1")
  (title_block (title "MotraCAM-CARRIER V1.1 — 02_CM0") (rev "V1.1") (company "unvx.cn"))
  (lib_symbols
{libtext}  )
{chr(10).join(items)}
  (embedded_fonts no)
)
'''
(K/'02_CM0.kicad_sch').write_text(out,encoding='utf-8')
print('wrote 02_CM0 symbols',len([x for x in placed if not x[0].startswith('#')]))
