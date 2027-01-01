import pcbnew,math
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
z=[z for z in b.Zones() if z.GetNetname()=='GND' and z.IsOnLayer(pcbnew.F_Cu)][0]
poly=z.GetFilledPolysList(pcbnew.F_Cu)
# find target outline bbox
idx=None
for i in range(poly.OutlineCount()):
 o=poly.Outline(i);pts=[(mm(o.CPoint(k).x),mm(o.CPoint(k).y)) for k in range(o.PointCount())]
 xs=[p[0] for p in pts];ys=[p[1] for p in pts]
 if 11<min(xs)<12 and 10<min(ys)<11: idx=i;break
print('idx',idx)
# obstacles non-GND on F/B nearby
segs=[];circ=[]
for t in b.GetTracks():
 if t.GetNetname()=='GND': continue
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition();circ.append((mm(q.x),mm(q.y),mm(t.GetWidth())/2))
 else:
  if t.GetLayer() not in (pcbnew.F_Cu,pcbnew.B_Cu): continue
  s=t.GetStart();e=t.GetEnd();segs.append((mm(s.x),mm(s.y),mm(e.x),mm(e.y),mm(t.GetWidth())/2))
for fp in b.GetFootprints():
 for p in fp.Pads():
  if p.GetNetname()=='GND': continue
  bb=p.GetBoundingBox();x0,y0=mm(bb.GetX()),mm(bb.GetY());x1,y1=x0+mm(bb.GetWidth()),y0+mm(bb.GetHeight());circ.append(((x0+x1)/2,(y0+y1)/2,max(x1-x0,y1-y0)/2))
def segd(px,py,x1,y1,x2,y2):
 dx=x2-x1;dy=y2-y1;L2=dx*dx+dy*dy
 if L2==0: return math.hypot(px-x1,py-y1)
 t=max(0,min(1,((px-x1)*dx+(py-y1)*dy)/L2));return math.hypot(px-(x1+t*dx),py-(y1+t*dy))
best=None
for yi in range(int(10*mm(0)),0): pass
for iy in range(104,133):
 for ix in range(113,150):
  x=ix/10.0; y=iy/10.0
  q=pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
  if not poly.Contains(q): continue
  d=99
  for x1,y1,x2,y2,r in segs:
   if max(x1,x2)<x-3 or min(x1,x2)>x+3 or max(y1,y2)<y-3 or min(y1,y2)>y+3: continue
   d=min(d,segd(x,y,x1,y1,x2,y2)-r)
  for cx,cy,r in circ:
   if abs(cx-x)>3 or abs(cy-y)>3: continue
   d=min(d,math.hypot(x-cx,y-cy)-r)
  if best is None or d>best[0]: best=(d,x,y)
print('best',best)
