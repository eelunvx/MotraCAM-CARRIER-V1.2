import sys; sys.path.insert(0,'/work/scripts'); import pcbnew, math
from v12_router_lib import F
B=pcbnew.B_Cu
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'; b=pcbnew.LoadBoard(P); mm=pcbnew.ToMM
V=(57.5,34.3); NEW=(57.2,36.5)
net20=b.FindNet('20V_PROTECTED')
for t in list(b.GetTracks()):
 if t.GetNetname()!='20V_PROTECTED': continue
 if isinstance(t,pcbnew.PCB_VIA):
  x,y=mm(t.GetPosition().x),mm(t.GetPosition().y)
  if math.hypot(x-V[0],y-V[1])<0.03: b.Remove(t); print('rm via')
 else:
  ax,ay,bx,by=mm(t.GetStart().x),mm(t.GetStart().y),mm(t.GetEnd().x),mm(t.GetEnd().y)
  # remove F stubs 57.5-57.6-58.0,34.7
  if t.GetLayer()==0 and ax>57.4 and bx>57.4 and ax<58.05 and bx<58.05 and ay>34.2 and by>34.2 and ay<34.8 and by<34.8:
   b.Remove(t); print('rm F',round(ax,2),round(ay,2),round(bx,2),round(by,2))
def addtrk(layer,a,c,w,net):
 t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[0]),pcbnew.FromMM(a[1]))); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(c[0]),pcbnew.FromMM(c[1]))); t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(layer); t.SetNet(net); b.Add(t)
v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(NEW[0]),pcbnew.FromMM(NEW[1]))); v.SetWidth(pcbnew.FromMM(0.6)); v.SetDrill(pcbnew.FromMM(0.3)); v.SetNet(net20); b.Add(v)
addtrk(F,(58.2,35.0),NEW,0.3,net20)
addtrk(B,V,NEW,0.3,net20)
net=b.FindNet('3V3_MCU')
pts=[(66.64,34.02),(66.6,34.0),(56.8,34.0),(56.8,35.5),(55.35,37.0),(55.35,39.2),(55.7,39.7)]
for a,c in zip(pts,pts[1:]): addtrk(F,a,c,0.15,net)
b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(P); print('fpath5 added')
