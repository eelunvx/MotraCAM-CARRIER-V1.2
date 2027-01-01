import sys; sys.path.insert(0,'/work/scripts'); import pcbnew
from v12_router_lib import F
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'; b=pcbnew.LoadBoard(P)
net=b.FindNet('3V3_MCU')
pts=[(66.64,34.02),(66.55,33.86),(64.0,33.86),(64.0,36.0),(62.8,36.0),(61.7,36.5),(61.55,36.6),(61.55,39.7),(60.0,39.7)]
for a,c in zip(pts,pts[1:]):
 t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[0]),pcbnew.FromMM(a[1]))); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(c[0]),pcbnew.FromMM(c[1]))); t.SetWidth(pcbnew.FromMM(0.15)); t.SetLayer(F); t.SetNet(net); b.Add(t)
v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(60.0),pcbnew.FromMM(39.7))); v.SetWidth(pcbnew.FromMM(0.6)); v.SetDrill(pcbnew.FromMM(0.3)); v.SetNet(net); b.Add(v)
b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(P); print('fpath added')
