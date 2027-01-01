import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
net=b.FindNet('GND')
pts=[(21.01,58.03),(24.01,58.03),(32.01,57.08),(52.58,53.01),(13.58,41.01),(8.23,39.98),(29.14,56.93),(54.08,56.14)]
for x,y in pts:
 v=pcbnew.PCB_VIA(b);v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y)));v.SetWidth(pcbnew.FromMM(0.5));v.SetDrill(pcbnew.FromMM(0.3));v.SetViaType(pcbnew.VIATYPE_THROUGH);v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu);v.SetNet(net);b.Add(v)
pcbnew.SaveBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb',b)
