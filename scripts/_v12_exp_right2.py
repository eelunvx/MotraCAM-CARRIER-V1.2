import sys; sys.path.insert(0,'/work/scripts'); import pcbnew
from v12_router_lib import F,B
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'; b=pcbnew.LoadBoard(P)
rem=[t for t in b.GetTracks() if t.GetNetname() in ('SHUTTER_MCU','FSIN_MCU')]
for t in rem: b.Remove(t)
print('removed',len(rem))
def mktrk(net,layer,a,c,w):
 t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[0]),pcbnew.FromMM(a[1]))); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(c[0]),pcbnew.FromMM(c[1]))); t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(layer); t.SetNet(net); b.Add(t)
def mkvia(net,x,y):
 v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))); v.SetWidth(pcbnew.FromMM(0.6)); v.SetDrill(pcbnew.FromMM(0.3)); v.SetNet(net); b.Add(v)
# SHUTTER new horizontal exit via74.0,36.62
ns=b.FindNet('SHUTTER_MCU')
mktrk(ns,F,(72.36,36.62),(74.0,36.62),0.15); mkvia(ns,74.0,36.62)
for a,c in zip([(74.0,36.62),(74.7,37.3),(74.7,41.6),(76.2,43.1)],[(74.7,37.3),(74.7,41.6),(76.2,43.1)]): mktrk(ns,B,a,c,0.15)
mkvia(ns,76.2,43.1)
f2=[(76.2,43.1),(75.6,43.7),(75.6,44.0),(75.5,44.1),(75.5,44.3),(75.3,44.5),(75.1,44.5),(74.75,44.94)]
for a,c in zip(f2,f2[1:]): mktrk(ns,F,a,c,0.15)
# FSIN pin12 via73.6,37.4 stub
nf=b.FindNet('FSIN_MCU'); mktrk(nf,F,(72.36,37.27),(73.0,37.3),0.15); mktrk(nf,F,(73.0,37.3),(73.6,37.4),0.15); mkvia(nf,73.6,37.4)
# EN_DBG pin14 via74.26,34.08 stub
ne=b.FindNet('EN_DBG'); mktrk(ne,F,(72.36,35.98),(74.4,35.98),0.15); mktrk(ne,F,(74.4,35.98),(74.4,34.08),0.15); mktrk(ne,F,(74.4,34.08),(74.26,34.08),0.15); mkvia(ne,74.26,34.08)
b.Save(P); print('saved right2')
