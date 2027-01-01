import sys; sys.path.insert(0,'/work/scripts'); import pcbnew
from v12_router_lib import F,B
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'; b=pcbnew.LoadBoard(P); mm=pcbnew.ToMM
tracks=list(b.GetTracks())
def near(a,c,t=0.06): return abs(a-c)<t
def pts(t): return [(mm(t.GetStart().x),mm(t.GetStart().y)),(mm(t.GetEnd().x),mm(t.GetEnd().y))]
rem=[]
for t in tracks:
 net=t.GetNetname()
 if net in ('SHUTTER_MCU','FSIN_MCU'):
  rem.append(t); continue
 if isinstance(t,pcbnew.PCB_VIA):
  x,y=mm(t.GetPosition().x),mm(t.GetPosition().y)
  if net=='GND' and near(x,74.0,0.08) and near(y,37.2,0.08): rem.append(t)
 else:
  if net=='GND' and t.GetLayer()==F:
   ps=pts(t)
   if any((near(p[0],74.0,0.08) and near(p[1],37.2,0.08)) or (near(p[0],74.4,0.08) and near(p[1],37.2,0.08)) for p in ps): rem.append(t)
for t in rem: b.Remove(t)
print('removed',len(rem))
def mktrk(net,layer,a,c,w):
 t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[0]),pcbnew.FromMM(a[1]))); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(c[0]),pcbnew.FromMM(c[1]))); t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(layer); t.SetNet(net); b.Add(t)
def mkvia(net,x,y):
 v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))); v.SetWidth(pcbnew.FromMM(0.6)); v.SetDrill(pcbnew.FromMM(0.3)); v.SetNet(net); b.Add(v)
# GND via R37 move
ng=b.FindNet('GND'); mktrk(ng,F,(74.78,37.57),(74.78,38.7),0.25); mkvia(ng,74.78,38.7)
# SHUTTER rebuild
ns=b.FindNet('SHUTTER_MCU')
f1=[(72.36,36.62),(73.5,36.62),(73.5,38.0),(73.9,38.4),(74.0,38.5)]
for a,c in zip(f1,f1[1:]): mktrk(ns,F,a,c,0.15)
mkvia(ns,74.0,38.5)
b1=[(74.0,38.5),(74.7,39.2),(74.7,41.6),(76.2,43.1)]
for a,c in zip(b1,b1[1:]): mktrk(ns,B,a,c,0.15)
mkvia(ns,76.2,43.1)
f2=[(76.2,43.1),(75.6,43.7),(75.6,44.0),(75.5,44.1),(75.5,44.3),(75.3,44.5),(75.1,44.5),(74.75,44.94)]
for a,c in zip(f2,f2[1:]): mktrk(ns,F,a,c,0.15)
b.Save(P); print('saved')
