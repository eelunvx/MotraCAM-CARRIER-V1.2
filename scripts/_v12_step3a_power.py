import sys; sys.path.insert(0,'/work/scripts')
import pcbnew,time
from v12_router_lib import Router
from _v12_route_lib2 import route_net
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'
b=pcbnew.LoadBoard(P); r=Router(b,margin=0.36)
heavy=['20V_PROTECTED','3V3_MCU','3V3_SENSOR','CM0_3V3','CHASSIS_GND','USB_VBUS','CM0_1V8']
med=['20V_IR','PORT_VCC_RAW','PORT_VCC_FUSED','SW_BUCK','IGND']
for n in heavy:
 print(n,'W0.30 ->',route_net(b,r,n,0.30,prefer_layer=1),flush=True)
for n in med:
 print(n,'W0.25 ->',route_net(b,r,n,0.25,prefer_layer=1),flush=True)
b.Save(P)
print('saved tracks',len(list(b.GetTracks())),'vias',sum(1 for x in b.GetTracks() if isinstance(x,pcbnew.PCB_VIA)))
