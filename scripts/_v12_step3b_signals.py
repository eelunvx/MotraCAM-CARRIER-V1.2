import sys, json, re; sys.path.insert(0,'/work/scripts')
import pcbnew, time
from v12_router_lib import Router
from _v12_route_lib2 import route_net
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'
b=pcbnew.LoadBoard(P)
# --- wide power-sensitive feedback nets first (0.20 mm, margin 0.32) ---
rw=Router(b,margin=0.32)
for n in ['COMP_BUCK','COMP_RC']:
 print('WIDE',n,'W0.20 ->',route_net(b,rw,n,0.20,prefer_layer=0),flush=True)
b.Save('/work/audit/_tmp_after_comp.kicad_pcb')
b=pcbnew.LoadBoard(P); r=Router(b,margin=0.28)
d=json.load(open('/work/audit/drc_step3a.json'))
un=set()
for u in d['unconnected_items']:
 n=re.search(r'\[([^\]]+)\]',u['items'][0]['description']).group(1); un.add(n)
un-={'COMP_BUCK','COMP_RC'}
first=['OVLO_5V','PGTH_5V','PG_5V','ILM_5V','EN_BUCK','STROBE_SENSOR','NRST_MCU','I2C_SDA_MCU','THVD_DI','SHDN_3V3','UART_CM0_TX','USB_CC1','I2C_SDA_CM0','I2C_SCL_MCU','EN_DBG','LED_nACT','SHUTTER_MCU','CM0_RUN_PG','CM0_nRPIBOOT','ADJ_3V3','UART_CM0_TX_BUF_IN']
hs=['CSI_CK_P','CSI_CK_N','CSI_D1_P','CSI_D1_N','CSI_D2_P','CSI_D2_N','USB_DP','USB_DN','USB_CC2','CAM_RX_P','CAM_RX_N','CAM_TX_P','CAM_TX_N','SD_DAT0','SD_DAT1','SD_DAT2','SD_DAT3','SD_CMD','SD_CLK','I2C_SCL_CM0','UART_MCU_RX','UART_MCU_TX','UART_CM0_RX','UART_MUX_SEL','FB_5V','RT_BUCK','EN_5V','DVDT_5V','SWCLK_BOOT0','SWDIO','BOOT','LED_A','IR_STROBE','IR_STROBE_SEL','STROBE_MCU','SHUTTER_SENSOR','SHUTTER_BUF_IN','FSIN_SENSOR','FSIN_MCU','FSIN_BUF_IN','CM0_GLOBAL_EN','CAM_GPIO','UART_CM0_TX_BUF']
order=[]
for n in first+hs:
 if n in un and n not in order: order.append(n)
order+=sorted([n for n in un if n not in order])
print('to route',len(order),flush=True)
fails=[]
for n in order:
 res=route_net(b,r,n,0.15,prefer_layer=1)
 print(n,'->',res,flush=True)
 if res[1]>0: fails.append((n,res[1]))
b.Save(P)
print('FAILS',fails)
print('saved tracks',len(list(b.GetTracks())),'vias',sum(1 for x in b.GetTracks() if isinstance(x,pcbnew.PCB_VIA)))
