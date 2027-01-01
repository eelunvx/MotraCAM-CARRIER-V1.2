import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
zp={}
for z in b.Zones():
 if z.GetNetname()=='GND': zp[z.GetLayer()]=z.GetFilledPolysList(z.GetLayer())
def in_any_plane(x,y):
 for L,p in zp.items():
  if L==0: continue
  if p.Contains(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))): return True
 return False
pts=[]
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA) and t.GetNetname()=='GND':
  q=t.GetPosition();x,y=mm(q.x),mm(q.y)
  if in_any_plane(x,y): pts.append((x,y,'via@%.2f,%.2f'%(x,y)))
for fp in b.GetFootprints():
 for p in fp.Pads():
  if p.GetNetname()!='GND': continue
  pth=p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH,pcbnew.PAD_ATTRIB_NPTH)
  if not pth: continue
  q=p.GetPosition();x,y=mm(q.x),mm(q.y)
  if in_any_plane(x,y): pts.append((x,y,fp.GetReference()+'pth'))
poly=zp[0]
def inside(x,y): return poly.Contains(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y)))
fl=[]
for i in range(poly.OutlineCount()):
 o=poly.Outline(i);pp=[(mm(o.CPoint(k).x),mm(o.CPoint(k).y)) for k in range(o.PointCount())]
 xs=[p[0] for p in pp];ys=[p[1] for p in pp]
 found=[nm for x,y,nm in pts if min(xs)-.1<=x<=max(xs)+.1 and min(ys)-.1<=y<=max(ys)+.1 and inside(x,y)]
 if not found: fl.append((i,min(xs),min(ys),max(xs),max(ys)))
print('true floating F islands',len(fl))
for f in fl: print(f)
