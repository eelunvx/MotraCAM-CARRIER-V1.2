#!/usr/bin/env python3
from pathlib import Path
import re, uuid
ROOT=Path(__file__).resolve().parent.parent
K=ROOT/'kicad'; NAME='MotraCAM-CARRIER-V1.1'
ROOT_UUID=str(uuid.uuid5(uuid.NAMESPACE_URL,'motracam-root-v1.1'))
SHEET_UUID=str(uuid.uuid5(uuid.NAMESPACE_URL,'motracam-sheet-01_POWER'))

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
def uid(seed): return str(uuid.uuid5(uuid.NAMESPACE_URL,'motracam-01-'+seed))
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

# ---- input ----
text('20V INPUT / PROTECTION (cold-plug only; RJ45 NON-STANDARD 20V, NOT PoE)',30,30,2.2)
place('MotraCAM:RJ45_CAM','J3','RJ45 20V INPUT',55,65,{'1':'CAM_RX_P','2':'CAM_RX_N','3':'CAM_TX_P','4':'PORT_VCC_RAW','5':'PORT_VCC_RAW','6':'CAM_TX_N','7':'GND','8':'GND','S1':'CHASSIS_GND'},'MotraCAM:RJ45_Amphenol_RJHSE5380')
place('Device:Fuse','F1','0.75A/63V slow 1206',140,65,{'1':'PORT_VCC_RAW','2':'PORT_VCC_FUSED'},'Fuse:Fuse_1206_3216Metric')
place('Device:D','D1','SMBJ24A',220,65,{'1':'PORT_VCC_FUSED','2':'GND'},'Diode_SMD:D_SMB')
place('Device:D','D2','SS36 reverse block',300,65,{'1':'20V_PROTECTED','2':'PORT_VCC_FUSED'},'Diode_SMD:D_SMB')
place('Device:C','C1','10uF/50V X7R 1210',385,65,{'1':'20V_PROTECTED','2':'GND'},'Capacitor_SMD:C_1210_3225Metric')
place('Device:C','C2','100nF/50V 0603',460,65,{'1':'20V_PROTECTED','2':'GND'},'Capacitor_SMD:C_0603_1608Metric')

# ---- buck ----
text('5V_CM0 BUCK: TPS54360DDAR (60V/3.5A), Vout=5.00V +/-3% (4.85-5.15V)',30,125,2.2)
place('MotraCAM:TPS54360','U1','TPS54360DDAR',115,195,{1:'BOOT',2:'20V_PROTECTED',3:'EN_BUCK',4:'RT_BUCK',5:'FB_5V',6:'COMP_BUCK',7:'GND',8:'SW_BUCK',9:'GND'},'Package_SO:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.29x3mm')
place('Device:C','C5','100nF/50V BOOT',250,140,{'1':'BOOT','2':'SW_BUCK'},'Capacitor_SMD:C_0603_1608Metric')
place('Device:L','L1','10uH/3.5A Isat>=6A',330,195,{'1':'SW_BUCK','2':'5V_BUCK'},'Inductor_SMD:L_Bourns_SRP7028A_7.3x6.6mm')
place('Device:D','D3','SS56',400,230,{'1':'SW_BUCK','2':'GND'},'Diode_SMD:D_SMB')
place('Device:C','C6','47uF/10V X5R 1210',485,195,{'1':'5V_BUCK','2':'GND'},'Capacitor_SMD:C_1210_3225Metric')
place('Device:C','C7','47uF/10V X5R 1210',560,195,{'1':'5V_BUCK','2':'GND'},'Capacitor_SMD:C_1210_3225Metric')
place('Device:C','C8','100nF/16V 0603',635,195,{'1':'5V_BUCK','2':'GND'},'Capacitor_SMD:C_0603_1608Metric')
# EN / RT / FB / COMP
place('Device:R','R1','121k 1%',60,285,{'1':'20V_PROTECTED','2':'EN_BUCK'},'Resistor_SMD:R_0603_1608Metric')
place('Device:R','R2','10k 1%',135,285,{'1':'EN_BUCK','2':'GND'},'Resistor_SMD:R_0603_1608Metric')
place('Device:C','C3','4.7uF/16V EN delay',210,285,{'1':'EN_BUCK','2':'GND'},'Capacitor_SMD:C_0805_2012Metric')
place('Device:R','R3','162k 1% RT',290,285,{'1':'RT_BUCK','2':'GND'},'Resistor_SMD:R_0603_1608Metric')
place('Device:R','R4','52.3k 1%',370,285,{'1':'5V_BUCK','2':'FB_5V'},'Resistor_SMD:R_0603_1608Metric')
place('Device:R','R5','10k 1%',445,285,{'1':'FB_5V','2':'GND'},'Resistor_SMD:R_0603_1608Metric')
place('Device:R','R6','10k COMP',520,285,{'1':'COMP_BUCK','2':'COMP_RC'},'Resistor_SMD:R_0603_1608Metric')
place('Device:C','C4','100pF COMP',595,285,{'1':'COMP_RC','2':'GND'},'Capacitor_SMD:C_0603_1608Metric')

# ---- 5V eFuse ----
text('5V_CM0 eFuse / OVP: TPS259474LRPWR (2.7-23V, 5.5A, 28mOhm); OVP 5.25V; ILIM ~1.5A',30,345,2.2)
place('MotraCAM:TPS259474','U3','TPS259474LRPWR',140,405,{1:'EN_5V',2:'OVLO_5V',3:'PG_5V',4:'PGTH_5V',5:'5V_BUCK',6:'5V_CM0',7:'DVDT_5V',8:'GND',9:'ILM_5V',10:'NC'},'Package_DFN_QFN:Texas_RPU0010A_VQFN-HR-10_2x2mm_P0.5mm')
place('Device:R','R7','100k 1%',55,435,{'1':'5V_BUCK','2':'EN_5V'},'Resistor_SMD:R_0603_1608Metric')
place('Device:R','R8','33k 1%',125,435,{'1':'EN_5V','2':'GND'},'Resistor_SMD:R_0603_1608Metric')
place('Device:R','R14','100k 1%',195,435,{'1':'5V_BUCK','2':'OVLO_5V'},'Resistor_SMD:R_0603_1608Metric')
place('Device:R','R15','29.4k 1%',265,435,{'1':'OVLO_5V','2':'GND'},'Resistor_SMD:R_0603_1608Metric')
place('Device:R','R16','100k 1%',335,435,{'1':'5V_CM0','2':'PGTH_5V'},'Resistor_SMD:R_0603_1608Metric')
place('Device:R','R17','31.6k 1%',405,435,{'1':'PGTH_5V','2':'GND'},'Resistor_SMD:R_0603_1608Metric')
place('Device:R','R18','100k 1% PG pullup',475,435,{'1':'PG_5V','2':'3V3_MCU'},'Resistor_SMD:R_0603_1608Metric')
place('Device:C','C9','10nF DVDT',545,435,{'1':'DVDT_5V','2':'GND'},'Capacitor_SMD:C_0603_1608Metric')
place('Device:R','R19','ILM SET TBD (10k placeholder)',615,435,{'1':'ILM_5V','2':'GND'},'Resistor_SMD:R_0603_1608Metric')
place('Device:C','C11','10uF/10V 0805',685,405,{'1':'5V_CM0','2':'GND'},'Capacitor_SMD:C_0805_2012Metric')
place('Device:C','C12','100nF/16V 0603',755,405,{'1':'5V_CM0','2':'GND'},'Capacitor_SMD:C_0603_1608Metric')

# ---- 3V3_MCU LDO ----
text('3V3_MCU: LT3012B (80V/250mA adjustable, TSSOP-16E); 16.9k/10k -> 3.34V; thermal pad mandatory',30,485,2.2)
place('MotraCAM:LT3012B','U2','LT3012B',135,545,{1:'GND',2:'NC',3:'3V3_MCU',4:'3V3_MCU',5:'ADJ_3V3',6:'GND',7:'NC',8:'GND',9:'GND',10:'NC',11:'SHDN_3V3',12:'NC',13:'20V_PROTECTED',14:'20V_PROTECTED',15:'NC',16:'GND',17:'GND'},'Package_SO:TSSOP-16-1EP_4.4x5mm_P0.65mm_EP3x3mm')
place('Device:R','R10','100k SHDN pullup',45,555,{'1':'20V_PROTECTED','2':'SHDN_3V3'},'Resistor_SMD:R_0603_1608Metric')
place('Device:R','R11','16.9k 1%',45,620,{'1':'3V3_MCU','2':'ADJ_3V3'},'Resistor_SMD:R_0603_1608Metric')
place('Device:R','R12','10k 1%',115,620,{'1':'ADJ_3V3','2':'GND'},'Resistor_SMD:R_0603_1608Metric')
place('Device:C','C13','1uF/50V',185,620,{'1':'20V_PROTECTED','2':'GND'},'Capacitor_SMD:C_0805_2012Metric')
place('Device:C','C14','10uF/10V',255,620,{'1':'3V3_MCU','2':'GND'},'Capacitor_SMD:C_0805_2012Metric')

# ---- 3V3_SENSOR LDO ----
text('3V3_SENSOR: TPS7A2033PDBVR (5V_CM0 -> 3.3V/300mA); only LT-9281',360,485,2.2)
place('MotraCAM:TPS7A2033','U4','TPS7A2033PDBVR',440,545,{1:'5V_CM0',2:'GND',3:'5V_CM0',4:'NC',5:'3V3_SENSOR'},'Package_TO_SOT_SMD:SOT-23-5')
place('Device:C','C15','1uF/10V',375,565,{'1':'5V_CM0','2':'GND'},'Capacitor_SMD:C_0603_1608Metric')
place('Device:C','C16','10uF/10V',515,565,{'1':'3V3_SENSOR','2':'GND'},'Capacitor_SMD:C_0805_2012Metric')

# ---- IR branch ----
text('20V_IR BRANCH: F2 0.5A/PTC -> 05_IR_SYNC J4; no bulk cap on CAM-CARRIER; 880uF only after TPS26625 on IR board',360,655,2.0)
place('Device:Fuse','F2','0.5A/PTC 1206',400,705,{'1':'20V_PROTECTED','2':'20V_IR'},'Fuse:Fuse_1206_3216Metric')

# ---- test points ----
text('TEST POINTS',30,755,2.0)
tps=[('TP1','20V_PROTECTED',60,790),('TP2','5V_BUCK',120,790),('TP3','5V_CM0',180,790),('TP4','3V3_MCU',240,790),('TP5','3V3_SENSOR',300,790),('TP6','20V_IR',360,790),('TP7','PG_5V',420,790),('TP8','GND',480,790)]
for ref,net,x,y in tps:
    # TP custom pin at (-2.54,0) angle 0; put net on pin 1
    place('MotraCAM:TP',ref,net,x,y,{'1':net},'TestPoint:TestPoint_Pad_D1.0mm')

# ---- power flags ----
for i,net in enumerate(['GND','20V_PROTECTED','5V_BUCK','5V_CM0','3V3_MCU','3V3_SENSOR','20V_IR']):
    pwrflag(net,60+i*95,850)

# ---- assemble sheet ----
emb='\n'.join(LIB.values())
lib_symbols='\n'.join('\t\t'+line if False else line for line in [])  # placeholder
sch=f'''(kicad_sch
\t(version 20250114)
\t(generator "eeschema")
\t(generator_version "9.0")
\t(uuid "{SHEET_UUID}")
\t(paper "A1")
\t(title_block
\t\t(title "MotraCAM-CARRIER V1.1 — 01_POWER")
\t\t(date "2026-12-29")
\t\t(rev "V1.1-r4-draft")
\t\t(company "MotraSystem")
\t\t(comment 1 "20V RJ45 input -> TPS54360 5V -> TPS25947 eFuse/OVP -> 5V_CM0; LT3012B 3V3_MCU; TPS7A2033 3V3_SENSOR; cold-plug only.")
\t)
\t(lib_symbols
{emb}
\t)
{chr(10).join(items)}
\t(sheet_instances (path "/" (page "2")))
\t(embedded_fonts no)
)
'''
(K/'01_POWER.kicad_sch').write_text(sch)
print('wrote 01_POWER with',len(placed),'symbols')
