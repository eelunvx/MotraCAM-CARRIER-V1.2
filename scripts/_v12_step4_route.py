import sys; sys.path.insert(0,'/work/scripts')
import pcbnew,time
from v12_router_lib import Router
from _v12_route_lib2 import route_net
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'; b=pcbnew.LoadBoard(P)
nets=['OVLO_5V','PGTH_5V','PG_5V','ILM_5V','EN_5V','ADJ_3V3','BOOT','CAM_GPIO','CAM_RX_P','CM0_GLOBAL_EN','CM0_nRPIBOOT','COMP_BUCK','COMP_RC','CSI_D2_N','EN_BUCK','I2C_SCL_CM0','I2C_SCL_MCU','I2C_SDA_CM0','I2C_SDA_MCU','IR_STROBE_SEL','LED_A','RT_BUCK','SD_CLK','SHUTTER_BUF_IN','SWCLK_BOOT0','SWDIO','UART_CM0_RX','UART_CM0_TX_BUF','UART_CM0_TX_BUF_IN','UART_MCU_RX','UART_MUX_SEL','USB_DN']
r=Router(b,margin=0.28); fails=[]
for n in nets:
 w=0.20 if n in ('COMP_BUCK','COMP_RC') else 0.15
 res=route_net(b,r,n,w,prefer_layer=1)
 print(n,f'W{w} ->',res,flush=True)
 if res[1]>0: fails.append((n,res[1]))
b.Save(P); print('FAILS',fails)
