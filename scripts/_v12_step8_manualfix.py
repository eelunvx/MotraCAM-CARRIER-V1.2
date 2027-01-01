import sys; sys.path.insert(0,'/work/scripts'); import pcbnew
from v12_router_lib import F,B
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'; b=pcbnew.LoadBoard(P); mm=pcbnew.ToMM
def near(a,c,t=0.06): return abs(a-c)<t
tracks=list(b.GetTracks())
def pts(t): return [(mm(t.GetStart().x),mm(t.GetStart().y)),(mm(t.GetEnd().x),mm(t.GetEnd().y))]
def match(a,c,p,t=0.06): return (near(p[0],a,t) and near(p[1],c,t))
rem=[]
chain=[(63.9,33.5),(64.6,34.2),(64.6,34.7),(64.7,34.8),(64.7,35.0),(65.7,36.0),(66.0,36.0)]
for t in tracks:
 net=t.GetNetname(); L=t.GetLayer()
 if isinstance(t,pcbnew.PCB_VIA):
  x,y=mm(t.GetPosition().x),mm(t.GetPosition().y)
  if net=='EN_DBG' and near(x,73.7,0.1) and near(y,36.4,0.1): rem.append(t)
  if net=='GND' and near(x,59.2,0.1) and near(y,27.2,0.1): rem.append(t)
 else:
  ps=pts(t)
  if net=='EN_DBG' and L in (F,B):
   if any((match(73.7,36.4,p,0.08) or match(73.3,36.0,p,0.08)) for p in ps) and any(match(73.7,36.4,p,0.08) for p in ps): rem.append(t)
   # remove F seg 73.3,36.0->73.7,36.4 and B seg 73.3,36.8->73.7,36.4
   if L==B and any(match(73.7,36.4,p,0.08) for p in ps): rem.append(t)
  if net=='GND' and L==F:
   if any(match(59.2,27.2,p,0.08) or match(59.2,27.9,p,0.08) for p in ps): rem.append(t)
  if net=='CM0_nRPIBOOT' and L==F:
   for c in chain:
    if any(match(c[0],c[1],p,0.08) for p in ps): rem.append(t); break
  if net=='3V3_MCU' and L==B:
   pass
# dedup by identity
seen=set(); rem2=[]
for t in rem:
 if id(t) not in seen: seen.add(id(t)); rem2.append(t)
rem=rem2
for t in rem: b.Remove(t)
print('removed',len(rem))
def mktrk(net,layer,a,c,w):
 t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[0]),pcbnew.FromMM(a[1]))); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(c[0]),pcbnew.FromMM(c[1]))); t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(layer); t.SetNet(net); b.Add(t)
def mkvia(net,x,y):
 v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))); v.SetWidth(pcbnew.FromMM(0.6)); v.SetDrill(pcbnew.FromMM(0.3)); v.SetNet(net); b.Add(v)
# EN_DBG via move to 74.3,36.0
ne=b.FindNet('EN_DBG'); mkvia(ne,74.3,36.0); mktrk(ne,F,(73.3,36.0),(74.3,36.0),0.15); mktrk(ne,B,(74.3,36.0),(73.3,36.8),0.15)
# SHUTTER route
ns=b.FindNet('SHUTTER_MCU'); 
for a,c in zip([(72.36,36.62),(73.4,36.62),(73.4,37.5),(74.0,38.1)],[(73.4,36.62),(73.4,37.5),(74.0,38.1),(74.0,38.5)]): mktrk(ns,F,a,c,0.15)
mkvia(ns,74.0,38.5); mktrk(ns,B,(74.0,38.5),(75.8,40.5),0.15); mktrk(ns,B,(75.8,40.5),(76.2,43.1),0.15); mkvia(ns,76.2,43.1)
fpts=[(76.2,43.1),(75.6,43.7),(75.6,44.0),(75.5,44.1),(75.5,44.3),(75.3,44.5),(75.1,44.5),(74.75,44.94)]
for a,c in zip(fpts,fpts[1:]): mktrk(ns,F,a,c,0.15)
# 3V3 U14.4 stub to via64.4,36.0
n3=b.FindNet('3V3_MCU'); mktrk(n3,F,(66.64,34.02),(64.4,34.02),0.15); mktrk(n3,F,(64.4,34.02),(64.4,36.0),0.15); mkvia(n3,64.4,36.0)
# GND via move 59.2,27.2 -> 59.55,27.1
ng=b.FindNet('GND'); mktrk(ng,F,(59.25,28.07),(59.55,27.1),0.25); mkvia(ng,59.55,27.1)
# ILM vias/stubs
ni=b.FindNet('ILM_5V'); mkvia(ni,58.75,27.4); mktrk(ni,F,(58.75,28.07),(58.75,27.4),0.15); mkvia(ni,55.3,29.53); mktrk(ni,F,(56.35,29.23),(55.3,29.53),0.15)
# edge fix
for t in tracks:
 if t.GetNetname()=='3V3_MCU' and not isinstance(t,pcbnew.PCB_VIA) and t.GetLayer()==B:
  ax,ay=mm(t.GetStart().x),mm(t.GetStart().y); bx,by=mm(t.GetEnd().x),mm(t.GetEnd().y); ch=False
  if abs(ay-0.6)<0.01: ay=0.66; ch=True
  if abs(by-0.6)<0.01: by=0.66; ch=True
  if ch: t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(ax),pcbnew.FromMM(ay))); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(bx),pcbnew.FromMM(by)))
b.Save(P); print('saved step8')
