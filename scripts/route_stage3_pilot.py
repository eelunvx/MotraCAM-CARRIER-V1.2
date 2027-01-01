import pcbnew,math
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
F=pcbnew.F_Cu; B=pcbnew.B_Cu
def net(n): return b.FindNet(n)
def track(nn,pts,w,layer=F):
 n=net(nn)
 for (x1,y1),(x2,y2) in zip(pts,pts[1:]):
  t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(x1),pcbnew.FromMM(y1))); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(x2),pcbnew.FromMM(y2)))
  t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(layer); t.SetNet(n); b.Add(t)
def via(nn,x,y,d=0.6,dr=0.3):
 v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y)))
 v.SetWidth(pcbnew.FromMM(d)); v.SetDrill(pcbnew.FromMM(dr)); v.SetLayerPair(F,B); v.SetNet(net(nn)); b.Add(v)
# SW_BUCK 0.5 mm
track('SW_BUCK',[(57.48,3.6),(59.2,3.6),(61.27,5.67),(61.27,7.5)],0.5)
track('SW_BUCK',[(61.27,7.5),(61.27,10.0),(56.5,10.0),(53.35,13.15),(53.35,14.5)],0.5)
track('SW_BUCK',[(53.35,15.0),(55.88,17.5),(55.88,18.16)],0.5)
# BOOT 0.2 mm F.Cu to via, B.Cu, F.Cu to C5.1
track('BOOT',[(52.52,3.6),(50.5,3.6)],0.2); via('BOOT',50.5,3.6)
track('BOOT',[(50.5,3.6),(50.5,19.6),(53.2,19.6)],0.2,B); via('BOOT',53.2,19.6)
track('BOOT',[(53.2,19.6),(54.33,18.47),(54.33,18.16)],0.2)
# 5V_BUCK L1.2 -> C6.1 -> C7.1 0.5 mm
track('5V_BUCK',[(66.72,6.0),(69.85,9.13),(69.85,10.12)],0.5)
track('5V_BUCK',[(69.85,8.77),(69.85,8.1),(75.05,8.1),(75.05,10.12)],0.5)
# USB_CC1 / USB_CC2 via B.Cu, avoid J2 PTH/NPTH
# CC1: R20.1 -> via(27.3,73.75) -> B.Cu y=74.8 -> via(41.25,74.8) -> F.Cu to J2.A5
track('USB_CC1',[(28.68,73.75),(27.3,73.75)],0.2); via('USB_CC1',27.3,73.75)
track('USB_CC1',[(27.3,73.75),(27.3,74.8),(41.25,74.8)],0.2,B); via('USB_CC1',41.25,74.8)
track('USB_CC1',[(41.25,74.8),(41.25,78.75)],0.2)
# CC2: R21.1 -> via(27.0,75.95) -> B.Cu y=75.5 -> via(38.25,75.5) -> F.Cu to J2.B5
track('USB_CC2',[(28.68,75.95),(27.0,75.95)],0.2); via('USB_CC2',27.0,75.95)
track('USB_CC2',[(27.0,75.95),(27.0,75.5),(38.25,75.5)],0.2,B); via('USB_CC2',38.25,75.5)
track('USB_CC2',[(38.25,75.5),(38.25,78.75)],0.2)
# input protection chain (0.6 mm PWR_20V)
track('PORT_VCC_FUSED',[(18.4,4.0),(22.85,4.0)],0.6)
track('PORT_VCC_FUSED',[(22.6,4.0),(22.6,11.0),(22.15,11.0)],0.6)
track('20V_PROTECTED',[(17.85,11.0),(17.85,13.0),(17.13,13.7),(17.13,14.96)],0.6)
track('20V_PROTECTED',[(17.13,14.96),(16.4,14.96),(16.4,13.3),(11.95,13.3),(11.95,15.82)],0.6)
# next batch: local right-side signals
track('UART_MCU_TX',[(64.86,39.67),(70.86,40.0)],0.2)
track('UART_CM0_TX_BUF_IN',[(58.33,49.95),(59.5,49.95),(59.5,47.0),(60.86,47.0)],0.2)
track('FSIN_BUF_IN',[(77.33,46.26),(77.33,44.95),(69.5,44.95),(69.5,47.0),(70.86,47.0)],0.2)
track('UART_MCU_RX',[(47.52,70.46),(45.2,70.46),(45.2,67.6),(58.5,67.6),(58.5,64.0),(60.86,64.0)],0.2)
b.Save('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
print('pilot routed tracks',len(list(b.GetTracks())))
