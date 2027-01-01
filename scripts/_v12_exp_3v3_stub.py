import sys; sys.path.insert(0,'/work/scripts'); import pcbnew
from v12_router_lib import F
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'; b=pcbnew.LoadBoard(P)
net=b.FindNet('3V3_MCU')
t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(66.64),pcbnew.FromMM(34.02))); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(64.7),pcbnew.FromMM(34.05))); t.SetWidth(pcbnew.FromMM(0.15)); t.SetLayer(F); t.SetNet(net); b.Add(t)
v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(64.7),pcbnew.FromMM(34.05))); v.SetWidth(pcbnew.FromMM(0.6)); v.SetDrill(pcbnew.FromMM(0.3)); v.SetNet(net); b.Add(v)
b.Save(P); print('stub added')
