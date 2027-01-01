import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');net=b.FindNet('GND')
for x,y in [(35.0,59.48),(40.99,59.48),(43.99,58.93)]:
 v=pcbnew.PCB_VIA(b);v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y)));v.SetWidth(pcbnew.FromMM(0.5));v.SetDrill(pcbnew.FromMM(0.3));v.SetViaType(pcbnew.VIATYPE_THROUGH);v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu);v.SetNet(net);b.Add(v)
pcbnew.SaveBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb',b)
