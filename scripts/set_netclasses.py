import json
p='/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pro'
d=json.load(open(p))
def cls(name,tw,cl,dw=None,dg=None,pri=0,vd=0.6,vdr=0.3):
 c=dict(bus_width=12,clearance=cl,diff_pair_gap=dg if dg is not None else 0.2,diff_pair_via_gap=0.25,diff_pair_width=dw if dw is not None else tw,line_style=0,microvia_diameter=0.3,microvia_drill=0.1,name=name,pcb_color='rgba(0, 0, 0, 0.000)',priority=pri,schematic_color='rgba(0, 0, 0, 0.000)',track_width=tw,via_diameter=vd,via_drill=vdr,wire_width=6)
 return c
classes=[
 cls('Default',0.2,0.2,pri=2147483647),
 cls('USB90',0.18,0.2,dw=0.18,dg=0.27,pri=1),
 cls('MIPI100',0.15,0.2,dw=0.15,dg=0.20,pri=2),
 cls('RS422',0.15,0.2,dw=0.15,dg=0.20,pri=3),
 cls('PWR_20V',0.6,0.25,pri=4,vd=0.8,vdr=0.4),
 cls('PWR_5V',0.5,0.25,pri=5,vd=0.7,vdr=0.35),
 cls('PWR_3V3',0.4,0.2,pri=6,vd=0.6,vdr=0.3),
]
patterns=[]
def add(c,names):
 for n in names: patterns.append({'netclass':c,'pattern':n})
add('USB90',['USB_DP','USB_DN'])
add('MIPI100',['CSI_CK_P','CSI_CK_N','CSI_D1_P','CSI_D1_N','CSI_D2_P','CSI_D2_N'])
add('RS422',['CAM_TX_P','CAM_TX_N','CAM_RX_P','CAM_RX_N'])
add('PWR_20V',['20V_PROTECTED','20V_IR','PORT_VCC_RAW','PORT_VCC_FUSED'])
add('PWR_5V',['5V_BUCK','5V_CM0','SW_BUCK','USB_VBUS'])
add('PWR_3V3',['3V3_MCU','3V3_SENSOR','CM0_3V3','CM0_1V8'])
d['net_settings']['classes']=classes
d['net_settings']['netclass_patterns']=patterns
d['net_settings']['netclass_assignments']=None
# keep min track width 0.15 for signal classes? board rules min 0.15
d['board']['design_settings']['rules']['min_track_width']=0.15
d['board']['design_settings']['rules']['min_clearance']=0.2
open(p,'w').write(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
print('netclasses set',len(classes),len(patterns))
