import pcbnew
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'; b=pcbnew.LoadBoard(P); mm=pcbnew.FromMM
rm=[t for t in b.GetTracks() if t.GetNetname()=='SW_BUCK']
for t in rm: b.Remove(t)
print('removed',len(rm))
NET=b.FindNet('SW_BUCK')
def pt(x,y): return pcbnew.VECTOR2I(mm(x),mm(y))
def trk(pts,w):
 for (x1,y1),(x2,y2) in zip(pts,pts[1:]):
  t=pcbnew.PCB_TRACK(b); t.SetStart(pt(x1,y1)); t.SetEnd(pt(x2,y2)); t.SetWidth(mm(w)); t.SetLayer(pcbnew.F_Cu); t.SetNet(NET); b.Add(t)
# U1.8 -> C5.2
trk([(58.78,1.75),(58.80,4.09)],0.4)
# U1.8 -> L1.1 (over top of L1 pad, avoiding GND via at59.8,5.1)
trk([(58.50,4.09),(61.20,4.09),(62.00,4.89)],0.4)
# L1.1 -> D3.1 F.Cu; tight 0.4 through via gap, 0.5 on open trunk
trk([(55.05,14.00),(55.45,13.70),(56.30,13.10),(56.90,12.50)],0.4)
trk([(56.90,12.65),(61.40,12.65),(62.00,12.05)],0.5)
trk([(62.00,12.05),(62.00,6.80)],0.5)
b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(P); print('saved')
