import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
targets=['USB_DP','USB_DN','USB_CC1','USB_CC2','CSI_CK_P','CSI_CK_N','CSI_D1_P','CSI_D1_N','CSI_D2_P','CSI_D2_N','PORT_VCC_RAW','PORT_VCC_FUSED','20V_PROTECTED','SW_BUCK','5V_BUCK','5V_CM0','BOOT','USB_VBUS']
for nn in targets:
 n=b.FindNet(nn)
 print('==',nn,'code',n.GetNetCode() if n else None)
 if not n: continue
 for fp in b.GetFootprints():
  for p in fp.Pads():
   if p.GetNetname()==nn:
    pos=p.GetPosition()
    print(' ',fp.GetReference()+'.'+p.GetNumber(),round(pcbnew.ToMM(pos.x),2),round(pcbnew.ToMM(pos.y),2),'size',round(pcbnew.ToMM(p.GetSize().x),2),round(pcbnew.ToMM(p.GetSize().y),2),'layer',p.GetLayerName())
