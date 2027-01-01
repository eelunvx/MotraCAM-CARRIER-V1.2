import pcbnew
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'; b=pcbnew.LoadBoard(P); mm=pcbnew.FromMM; tom=pcbnew.ToMM
trks=list(b.GetTracks())
def find_seg(nm,layer,p1,p2):
 for t in trks:
  if isinstance(t,pcbnew.PCB_VIA) or t.GetNetname()!=nm or t.GetLayer()!=layer: continue
  s,e=t.GetStart(),t.GetEnd(); a=(round(tom(s.x),2),round(tom(s.y),2)); c=(round(tom(e.x),2),round(tom(e.y),2))
  if {a,c}=={p1,p2}: return t
 return None
changes=[
 ('5V_BUCK',pcbnew.F_Cu,(59.88,29.25),(60.10,29.30),0.3),
 ('5V_BUCK',pcbnew.F_Cu,(60.10,29.30),(60.50,29.30),0.3),
 ('5V_BUCK',pcbnew.F_Cu,(60.50,29.30),(60.50,30.50),0.2),
 ('5V_CM0',pcbnew.F_Cu,(59.70,28.75),(60.10,28.70),0.25),
 ('5V_CM0',pcbnew.F_Cu,(60.10,28.70),(60.40,28.70),0.25),
 ('5V_CM0',pcbnew.F_Cu,(60.40,28.70),(60.60,28.50),0.25),
 ('5V_CM0',pcbnew.F_Cu,(61.58,28.70),(61.20,28.30),0.25),
 ('5V_CM0',pcbnew.F_Cu,(61.20,28.30),(61.20,27.90),0.25),
]
for nm,l,p1,p2,w in changes:
 t=find_seg(nm,l,p1,p2); print(nm,p1,t is not None)
 if t: t.SetWidth(mm(w))
b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(P)
