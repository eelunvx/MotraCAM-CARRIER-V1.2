import sys; sys.path.insert(0,'/work/scripts'); import pcbnew
from v12_router_lib import F,B
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'; b=pcbnew.LoadBoard(P); mm=pcbnew.ToMM
def near(a,c,t=0.06): return abs(a-c)<t
tracks=list(b.GetTracks())
def pts(t): return [(mm(t.GetStart().x),mm(t.GetStart().y)),(mm(t.GetEnd().x),mm(t.GetEnd().y))]
def match(a,c,p,t=0.08): return near(p[0],a,t) and near(p[1],c,t)
chain=[(63.9,33.5),(64.6,34.2),(64.6,34.7),(64.7,34.8),(64.7,35.0),(65.7,36.0),(66.0,36.0)]
rem=[]
for t in tracks:
 if t.GetNetname()!='CM0_nRPIBOOT' or isinstance(t,pcbnew.PCB_VIA) or t.GetLayer()!=F: continue
 ps=pts(t)
 if any((match(a,c,ps[0]) or match(a,c,ps[1])) for a,c in chain): rem.append(t)
for t in rem: b.Remove(t)
print('removed',len(rem))
def mktrk(net,layer,a,c,w):
 t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[0]),pcbnew.FromMM(a[1]))); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(c[0]),pcbnew.FromMM(c[1]))); t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(layer); t.SetNet(net); b.Add(t)
nn=b.FindNet('CM0_nRPIBOOT'); pts2=[(64.4,33.0),(64.0,34.2),(64.0,34.9),(64.5,35.5),(65.3,36.1)]
for a,c in zip(pts2,pts2[1:]): mktrk(nn,B,a,c,0.15)
b.Save(P); print('saved bridge')
