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
for nm,layer,p1,p2,w in [
 ('20V_PROTECTED',pcbnew.B_Cu,(57.50,34.30),(54.10,30.90),0.5),
 ('20V_IR',pcbnew.B_Cu,(5.80,55.30),(5.80,67.50),0.4),
 ('20V_IR',pcbnew.B_Cu,(4.50,54.00),(5.80,55.30),0.4),
 ('20V_IR',pcbnew.B_Cu,(6.00,39.20),(8.80,39.20),0.5),
 ('PORT_VCC_FUSED',pcbnew.F_Cu,(13.20,5.50),(15.35,5.50),0.5),
 ('PORT_VCC_RAW',pcbnew.F_Cu,(9.60,4.50),(10.20,5.30),0.5),
]:
 t=find_seg(nm,layer,p1,p2); print('widen',nm,p1,'found',t is not None)
 if t: t.SetWidth(mm(w))
t=find_seg('20V_PROTECTED',pcbnew.B_Cu,(41.10,14.50),(17.00,14.50)); print('del PROT H',t is not None)
if t: b.Remove(t)
add_seg('20V_PROTECTED',pcbnew.B_Cu,[(41.10,14.50),(40.80,14.50)],0.3)
add_seg('20V_PROTECTED',pcbnew.B_Cu,[(40.80,14.50),(17.00,14.50)],0.6)
t=find_seg('20V_PROTECTED',pcbnew.B_Cu,(10.50,19.30),(10.50,35.90)); print('del PROT V',t is not None)
if t: b.Remove(t)
add_seg('20V_PROTECTED',pcbnew.B_Cu,[(10.50,19.30),(10.50,34.10)],0.5)
add_seg('20V_PROTECTED',pcbnew.B_Cu,[(10.50,34.10),(10.50,35.90)],0.3)
t=find_seg('20V_IR',pcbnew.B_Cu,(4.50,48.30),(4.50,54.00)); print('del IR',t is not None)
if t: b.Remove(t)
add_seg('20V_IR',pcbnew.B_Cu,[(4.50,48.30),(4.20,48.60),(4.20,53.70),(4.50,54.00)],0.5)
b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(P); print('saved')
