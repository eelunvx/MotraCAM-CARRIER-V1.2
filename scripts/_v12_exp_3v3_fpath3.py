import sys; sys.path.insert(0,'/work/scripts'); import pcbnew
from v12_router_lib import F
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'; b=pcbnew.LoadBoard(P)
net=b.FindNet('3V3_MCU')
pts=[(66.64,34.02),(66.55,33.86),(65.55,33.86),(65.45,33.65),(55.4,33.65),(55.4,39.7),(55.7,39.7)]
for a,c in zip(pts,pts[1:]):
 t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[0]),pcbnew.FromMM(a[1]))); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(c[0]),pcbnew.FromMM(c[1]))); t.SetWidth(pcbnew.FromMM(0.15)); t.SetLayer(F); t.SetNet(net); b.Add(t)
b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(P); print('fpath3 added')
