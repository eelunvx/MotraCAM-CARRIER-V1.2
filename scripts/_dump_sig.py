import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
for nn in ['I2C_SCL_MCU','I2C_SDA_MCU','UART_CM0_TX','UART_CM0_TX_BUF','UART_CM0_TX_BUF_IN','UART_MCU_TX','UART_MUX_SEL','THVD_DI','UART_MCU_RX','UART_CM0_RX','CAM_TX_P','CAM_TX_N','CAM_RX_P','CAM_RX_N','NRST_MCU','SWDIO','SWCLK_BOOT0','LED_A','LED_nACT','CM0_nRPIBOOT','FSIN_MCU','FSIN_BUF_IN','FSIN_SENSOR','SHUTTER_MCU','SHUTTER_BUF_IN','SHUTTER_SENSOR','STROBE_MCU','STROBE_SENSOR','IR_STROBE','IR_STROBE_SEL','I2C_SCL_CM0','I2C_SDA_CM0','SD_CLK','SD_CMD','SD_DAT0','SD_DAT1','SD_DAT2','SD_DAT3']:
 print('==',nn)
 for fp in b.GetFootprints():
  for p in fp.Pads():
   if p.GetNetname()==nn:
    pos=p.GetPosition(); print(' ',fp.GetReference()+'.'+p.GetNumber(),round(pcbnew.ToMM(pos.x),2),round(pcbnew.ToMM(pos.y),2),round(pcbnew.ToMM(p.GetSize().x),2),round(pcbnew.ToMM(p.GetSize().y),2))
