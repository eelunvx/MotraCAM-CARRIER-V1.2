import sys; sys.path.insert(0,'/work/scripts'); import pcbnew, math
from v12_router_lib import F
B=pcbnew.B_Cu
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'; b=pcbnew.LoadBoard(P); mm=pcbnew.ToMM
def addtrk(layer,a,c,w,net):
 t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[0]),pcbnew.FromMM(a[1]))); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(c[0]),pcbnew.FromMM(c[1]))); t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(layer); t.SetNet(net); b.Add(t)
def addvia(a,net):
 v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(a[0]),pcbnew.FromMM(a[1]))); v.SetWidth(pcbnew.FromMM(0.6)); v.SetDrill(pcbnew.FromMM(0.3)); v.SetNet(net); b.Add(v); return v
# rip PG_5V all
pg=[t for t in b.GetTracks() if t.GetNetname()=='PG_5V']
for t in pg: b.Remove(t)
print('PG ripped',len(pg))
# reroute 5V_BUCK B vertical x59.9 y21.5-29.9 into bulge right around new GND via
buck=b.FindNet('5V_BUCK')
old=[t for t in b.GetTracks() if t.GetNetname()=='5V_BUCK' and not isinstance(t,pcbnew.PCB_VIA) and t.GetLayer()==B and abs(mm(t.GetStart().x)-59.9)<0.02 and abs(mm(t.GetEnd().x)-59.9)<0.02 and abs(mm(t.GetStart().y)-mm(t.GetEnd().y))>8]
for t in old: b.Remove(t); print('rm 5v vert')
buck_pts=[(59.9,21.5),(59.9,26.2),(60.2,26.8),(60.2,27.5),(59.9,28.0),(59.9,29.9)]
for a,c in zip(buck_pts,buck_pts[1:]): addtrk(B,a,c,0.2,buck)
# GND via + track
gnd=b.FindNet('GND'); OLD=(59.2,27.2); NEW=(59.55,27.1)
for t in list(b.GetTracks()):
 if isinstance(t,pcbnew.PCB_VIA):
  x,y=mm(t.GetPosition().x),mm(t.GetPosition().y)
  if t.GetNetname()=='GND' and math.hypot(x-OLD[0],y-OLD[1])<0.03: b.Remove(t)
 elif t.GetNetname()=='GND' and t.GetLayer()==0:
  ax,ay,bx,by=mm(t.GetStart().x),mm(t.GetStart().y),mm(t.GetEnd().x),mm(t.GetEnd().y)
  if (math.hypot(ax-OLD[0],ay-OLD[1])<0.03 and math.hypot(bx-59.2,by-27.9)<0.03) or (math.hypot(bx-OLD[0],by-OLD[1])<0.03 and math.hypot(ax-59.2,ay-27.9)<0.03):
   b.Remove(t); print('rm GND seg')
addvia(NEW,gnd)
addtrk(F,(59.2,27.9),(59.4,27.55),0.25,gnd)
addtrk(F,(59.4,27.55),NEW,0.25,gnd)
# ILM
ilm=b.FindNet('ILM_5V')
addvia((58.75,27.4),ilm); addtrk(F,(58.75,28.07),(58.75,27.4),0.15,ilm)
addvia((55.3,29.53),ilm); addtrk(F,(56.35,29.23),(55.3,29.53),0.15,ilm)
pts=[(58.75,27.4),(57.35,27.4),(57.35,31.35),(56.6,31.5),(55.95,31.15),(55.3,29.53)]
for a,c in zip(pts,pts[1:]): addtrk(B,a,c,0.15,ilm)
b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(P); print('ilm f2 added')
