import sys; sys.path.insert(0,'/work/scripts'); import pcbnew
from v12_router_lib import F,B
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'; b=pcbnew.LoadBoard(P); mm=pcbnew.ToMM
def near(a,c,t=0.06): return abs(a-c)<t
tracks=list(b.GetTracks())
def pts(t): return [(mm(t.GetStart().x),mm(t.GetStart().y)),(mm(t.GetEnd().x),mm(t.GetEnd().y))]
def match(a,c,p,t=0.08): return near(p[0],a,t) and near(p[1],c,t)
rem=[]
for t in tracks:
 net=t.GetNetname()
 if isinstance(t,pcbnew.PCB_VIA):
  x,y=mm(t.GetPosition().x),mm(t.GetPosition().y)
  if net=='EN_DBG' and near(x,74.26,0.1) and near(y,34.08,0.1): rem.append(t)
  if net=='FSIN_MCU' and near(x,73.6,0.1) and near(y,37.4,0.1): rem.append(t)
  if net=='GND' and near(x,74.78,0.1) and near(y,38.7,0.1): rem.append(t)
 else:
  ps=pts(t); L=t.GetLayer()
  if net=='EN_DBG' and L==F:
   if any((match(74.4,35.98,p) and match(72.36,35.98,p)) for p in ps) or any((match(74.4,34.08,p) or match(74.26,34.08,p)) for p in ps): rem.append(t)
  if net=='FSIN_MCU' and L==F:
   if any(match(73.6,37.4,p) for p in ps): rem.append(t)
  if net=='GND' and L==F:
   if any((match(74.78,37.57,p) and match(74.78,38.7,p)) for p in ps): rem.append(t)
seen=set(); rem=list({id(t):t for t in rem}.values())
for t in rem: b.Remove(t)
print('removed',len(rem))
def mktrk(net,layer,a,c,w):
 t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[0]),pcbnew.FromMM(a[1]))); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(c[0]),pcbnew.FromMM(c[1]))); t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(layer); t.SetNet(net); b.Add(t)
def mkvia(net,x,y):
 v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))); v.SetWidth(pcbnew.FromMM(0.6)); v.SetDrill(pcbnew.FromMM(0.3)); v.SetNet(net); b.Add(v)
ng=b.FindNet('GND'); mktrk(ng,F,(74.78,37.57),(75.35,38.6),0.25); mkvia(ng,75.35,38.6)
# edge shift
for t in tracks:
 if t.GetNetname()=='3V3_MCU' and not isinstance(t,pcbnew.PCB_VIA) and t.GetLayer()==B:
  ax,ay=mm(t.GetStart().x),mm(t.GetStart().y); bx,by=mm(t.GetEnd().x),mm(t.GetEnd().y); ch=False
  if abs(ay-0.6)<0.01: ay=0.66; ch=True
  if abs(by-0.6)<0.01: by=0.66; ch=True
  if ch: t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(ax),pcbnew.FromMM(ay))); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(bx),pcbnew.FromMM(by)))
b.Save(P); print('saved cleanup')
