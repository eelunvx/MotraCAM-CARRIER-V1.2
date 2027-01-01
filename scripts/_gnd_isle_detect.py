import pcbnew,math
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
z=[z for z in b.Zones() if z.GetNetname()=='GND' and z.IsOnLayer(pcbnew.F_Cu)][0]
poly=z.GetFilledPolysList(pcbnew.F_Cu)
# collect GND vias and GND pads on F
gpts=[]
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA) and t.GetNetname()=='GND':
  q=t.GetPosition();gpts.append(('via',mm(q.x),mm(q.y)))
for fp in b.GetFootprints():
 for p in fp.Pads():
  if p.GetNetname()!='GND': continue
  if not p.IsOnLayer(pcbnew.F_Cu): continue
  bb=p.GetBoundingBox();x0,y0=mm(bb.GetX()),mm(bb.GetY());x1,y1=x0+mm(bb.GetWidth()),y0+mm(bb.GetHeight())
  gpts.append(('pad '+fp.GetReference()+'.'+p.GetNumber(),(x0+x1)/2,(y0+y1)/2))
def inside(poly,x,y): return poly.Contains(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y)))
res=[]
for i in range(poly.OutlineCount()):
 o=poly.Outline(i);pts=[(mm(o.CPoint(k).x),mm(o.CPoint(k).y)) for k in range(o.PointCount())]
 xs=[p[0] for p in pts];ys=[p[1] for p in pts];a=0
 for (x1,y1),(x2,y2) in zip(pts,pts[1:]+pts[:1]): a+=x1*y2-x2*y1
 area=abs(a)/2
 found=[]
 for typ,x,y in gpts:
  if x>=min(xs)-.1 and x<=max(xs)+.1 and y>=min(ys)-.1 and y<=max(ys)+.1:
   if inside(poly,x,y): found.append(typ)
 res.append((area,i,min(xs),min(ys),max(xs),max(ys),found))
res.sort()
for area,i,x0,y0,x1,y1,found in res[:30]:
 print(f'isl{i} area={area:.2f} bbox=({x0:.2f},{y0:.2f})-({x1:.2f},{y1:.2f}) conn={len(found)} {found[:3]}')
