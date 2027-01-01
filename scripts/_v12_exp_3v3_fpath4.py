import sys; sys.path.insert(0,'/work/scripts'); import pcbnew, math
from v12_router_lib import F
B=pcbnew.B_Cu
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'; b=pcbnew.LoadBoard(P); mm=pcbnew.ToMM
# 1) move 20V via 57.5,34.3 -> 56.0,35.0, keep net connected
V=(57.5,34.3); NEW=(56.0,35.0)
net20=b.FindNet('20V_PROTECTED')
del_items=[]
for t in list(b.GetTracks()):
 if t.GetNetname()!='20V_PROTECTED': continue
 if isinstance(t,pcbnew.PCB_VIA):
  x,y=mm(t.GetPosition().x),mm(t.GetPosition().y)
  if math.hypot(x-V[0],y-V[1])<0.03: b.Remove(t)
 else:
  ax,ay,bx,by=mm(t.GetStart().x),mm(t.GetStart().y),mm(t.GetEnd().x),mm(t.GetEnd().y)
  if t.GetLayer()==0 and ((math.hypot(ax-V[0],ay-V[1])<0.03 and math.hypot(bx-57.6,by-34.3)<0.03) or (math.hypot(bx-V[0],by-V[1])<0.03 and math.hypot(ax-57.6,ay-34.3)<0.03)):
   b.Remove(t); print('removed F stub',ax,ay,bx,by)
def addtrk(layer,a,c,w,net):
 t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[0]),pcbnew.FromMM(a[1]))); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(c[0]),pcbnew.FromMM(c[1]))); t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(layer); t.SetNet(net); b.Add(t)
v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(NEW[0]),pcbnew.FromMM(NEW[1]))); v.SetWidth(pcbnew.FromMM(0.6)); v.SetDrill(pcbnew.FromMM(0.3)); v.SetNet(net20); b.Add(v)
addtrk(F,(57.6,34.3),NEW,0.3,net20)
addtrk(B,V,NEW,0.3,net20)
# 2) 3V3 F path to existing via 55.7,39.7
net=b.FindNet('3V3_MCU')
pts=[(66.64,34.02),(66.6,34.0),(56.8,34.0),(56.8,35.5),(55.35,37.0),(55.35,39.2),(55.7,39.7)]
for a,c in zip(pts,pts[1:]): addtrk(F,a,c,0.15,net)
b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(P); print('fpath4 added')
