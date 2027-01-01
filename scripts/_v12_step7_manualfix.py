import sys; sys.path.insert(0,'/work/scripts'); import pcbnew
from v12_router_lib import F,B
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'; b=pcbnew.LoadBoard(P); mm=pcbnew.ToMM
def near(a,c,t=0.06): return abs(a-c)<t
tracks=list(b.GetTracks())
def seg_end(t): return (mm(t.GetStart().x),mm(t.GetStart().y),mm(t.GetEnd().x),mm(t.GetEnd().y))
rem=[]
for t in tracks:
 net=t.GetNetname()
 if isinstance(t,pcbnew.PCB_VIA):
  x,y=mm(t.GetPosition().x),mm(t.GetPosition().y)
  if net=='GND' and near(x,74.0,0.1) and near(y,37.2,0.1): rem.append(t)
  if net=='SHUTTER_MCU' and near(x,73.7,0.1) and near(y,36.4,0.1): rem.append(t)
 else:
  ax,ay,bx,by=seg_end(t)
  pts=[(ax,ay),(bx,by)]
  if net=='GND' and any((near(x,74.0,0.1) and near(y,37.2,0.1)) or (near(x,74.4,0.1) and near(y,37.2,0.1)) for x,y in pts): rem.append(t)
  if net=='SHUTTER_MCU' and t.GetLayer() in (F,B):
   if any((near(x,73.7,0.1) and near(y,36.4,0.1)) or (near(x,73.3,0.1) and near(y,36.8,0.1)) for x,y in pts): rem.append(t)
for t in rem: b.Remove(t)
print('removed',len(rem))
def mktrk(net,layer,a,c,w):
 t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[0]),pcbnew.FromMM(a[1]))); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(c[0]),pcbnew.FromMM(c[1]))); t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(layer); t.SetNet(net); b.Add(t)
def mkvia(net,x,y):
 v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))); v.SetWidth(pcbnew.FromMM(0.6)); v.SetDrill(pcbnew.FromMM(0.3)); v.SetNet(net); b.Add(v)
ng=b.FindNet('GND'); mktrk(ng,F,(74.78,37.57),(74.78,38.7),0.25); mkvia(ng,74.78,38.7)
ns=b.FindNet('SHUTTER_MCU'); mkvia(ns,74.2,36.9); mktrk(ns,F,(73.5,36.6),(74.2,36.9),0.15); mktrk(ns,B,(74.2,36.9),(73.3,39.5),0.15)
# edge y0.6->0.66
for t in tracks:
 if t.GetNetname()=='3V3_MCU' and not isinstance(t,pcbnew.PCB_VIA) and t.GetLayer()==B:
  ax,ay,bx,by=seg_end(t); ch=False
  if abs(ay-0.6)<0.01: ay=0.66; ch=True
  if abs(by-0.6)<0.01: by=0.66; ch=True
  if ch:
   t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(ax),pcbnew.FromMM(ay))); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(bx),pcbnew.FromMM(by)))
# U14.4 manual stub + ILM_5V manual
n33=b.FindNet('3V3_MCU'); pts=[(66.64,34.02),(65.3,34.02),(65.3,31.2),(69.5,31.2),(69.5,30.8)]
for a,c in zip(pts,pts[1:]): mktrk(n33,F,a,c,0.15)
nil=b.FindNet('ILM_5V'); pts2=[(58.75,27.80),(58.55,27.50),(57.45,27.50),(57.45,29.23),(56.35,29.23)]
for a,c in zip(pts2,pts2[1:]): mktrk(nil,F,a,c,0.15)
b.Save(P); print('manual fixes done')
