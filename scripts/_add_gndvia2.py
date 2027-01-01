import pcbnew
P='/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb';b=pcbnew.LoadBoard(P)
n=b.FindNet('GND')
v=pcbnew.PCB_VIA(b);v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(13.9),pcbnew.FromMM(19.9)));v.SetWidth(pcbnew.FromMM(0.6));v.SetDrill(pcbnew.FromMM(0.3));v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu);v.SetNet(n);b.Add(v)
pcbnew.SaveBoard(P,b);print('added GND via 13.9,19.9')
