import pcbnew
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'; b=pcbnew.LoadBoard(P); mm=pcbnew.FromMM; tom=pcbnew.ToMM
trks=list(b.GetTracks())
def pt(x,y): return pcbnew.VECTOR2I(mm(x),mm(y))
def find_seg(nm,layer,p1,p2):
 for t in trks:
  if isinstance(t,pcbnew.PCB_VIA) or t.GetNetname()!=nm or t.GetLayer()!=layer: continue
  s,e=t.GetStart(),t.GetEnd(); a=(round(tom(s.x),2),round(tom(s.y),2)); c=(round(tom(e.x),2),round(tom(e.y),2))
  if {a,c}=={p1,p2}: return t
 return None
def add_seg(nm,layer,pts,w):
 net=b.FindNet(nm)
 for (x1,y1),(x2,y2) in zip(pts,pts[1:]):
  t=pcbnew.PCB_TRACK(b); t.SetStart(pt(x1,y1)); t.SetEnd(pt(x2,y2)); t.SetWidth(mm(w)); t.SetLayer(layer); t.SetNet(net); b.Add(t)
# direct F.Cu output loop L1.2 -> C6.1 / C8.1 (0.8 mm)
add_seg('5V_BUCK',pcbnew.F_Cu,[(68.00,6.00),(71.33,3.60)],0.8)
add_seg('5V_BUCK',pcbnew.F_Cu,[(68.00,6.00),(71.22,6.90)],0.8)
# widen L1.2 feed to plane via 65.9,4.3 and cap-to-plane vias
for nm,layer,p1,p2,w in [
 ('5V_BUCK',pcbnew.F_Cu,(67.72,6.00),(66.30,4.30),0.5),
 ('5V_BUCK',pcbnew.F_Cu,(66.30,4.30),(65.90,4.30),0.5),
 ('5V_BUCK',pcbnew.F_Cu,(71.33,3.60),(70.80,2.30),0.5),
 ('5V_BUCK',pcbnew.F_Cu,(70.80,2.30),(70.40,2.30),0.5),
 ('5V_BUCK',pcbnew.F_Cu,(71.22,6.90),(70.80,6.50),0.5),
 ('5V_BUCK',pcbnew.F_Cu,(70.80,6.50),(70.40,6.50),0.5),
 ('5V_BUCK',pcbnew.B_Cu,(56.60,30.60),(56.60,21.60),0.4),
 ('5V_BUCK',pcbnew.B_Cu,(63.10,23.30),(63.10,19.40),0.4),
 ('5V_CM0',pcbnew.F_Cu,(66.20,15.70),(66.20,18.70),0.2),
 ('5V_CM0',pcbnew.F_Cu,(66.30,18.80),(66.30,21.00),0.2),
]:
 t=find_seg(nm,layer,p1,p2); print('widen',nm,p1,'found',t is not None)
 if t: t.SetWidth(mm(w))
b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(P); print('saved')
