import pcbnew
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'; b=pcbnew.LoadBoard(P)
rm={'CM0_nRPIBOOT','3V3_SENSOR','SHUTTER_MCU','CAM_TX_P','THVD_DI','3V3_MCU','USB_DP','USB_CC1','USB_DN','UART_MCU_RX','EN_DBG','I2C_SDA_CM0'}
c=0
for t in list(b.GetTracks()):
 if t.GetNetname() in rm: b.Remove(t); c+=1
b.Save(P); print('removed',c)
