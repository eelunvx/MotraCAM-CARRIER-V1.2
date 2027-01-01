import sys; sys.path.insert(0,'/work/scripts'); import pcbnew
from v12_router_lib import F
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'; b=pcbnew.LoadBoard(P)
net=b.FindNet('EN_DBG')
t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(72.36),pcbnew.FromMM(35.98))); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(73.9),pcbnew.FromMM(35.98))); t.SetWidth(pcbnew.FromMM(0.15)); t.SetLayer(F); t.SetNet(net); b.Add(t)
v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(73.9),pcbnew.FromMM(35.98))); v.SetWidth(pcbnew.FromMM(0.6)); v.SetDrill(pcbnew.FromMM(0.3)); v.SetNet(net); b.Add(v)
b.Save(P)
