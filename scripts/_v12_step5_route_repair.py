import sys; sys.path.insert(0,'/work/scripts')
import pcbnew,time
from v12_router_lib import Router
from _v12_route_lib2 import route_net
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'; b=pcbnew.LoadBoard(P)
r=Router(b,margin=0.28)
order=['I2C_SDA_CM0','CM0_nRPIBOOT','EN_DBG','THVD_DI','UART_MCU_RX','USB_DN','USB_DP','USB_CC1','CAM_TX_P','SHUTTER_MCU']
fails=[]
for n in order:
 res=route_net(b,r,n,0.15,prefer_layer=1); print(n,'->',res,flush=True)
 if res[1]>0: fails.append((n,res[1]))
# power rails wide last
rw=Router(b,margin=0.36)
for n in ['3V3_MCU','3V3_SENSOR']:
 res=route_net(b,rw,n,0.30,prefer_layer=1); print('WIDE',n,'->',res,flush=True)
 if res[1]>0: fails.append((n,res[1]))
b.Save(P); print('FAILS',fails)
