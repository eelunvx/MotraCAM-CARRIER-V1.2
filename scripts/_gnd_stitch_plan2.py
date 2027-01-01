import pcbnew,math
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
z=[z for z in b.Zones() if z.GetNetname()=='GND' and z.IsOnLayer(pcbnew.F_Cu)][0]
poly=z.GetFilledPolysList(pcbnew.F_Cu)
segs=[];circ=[];rects=[]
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
  bb=p.GetBoundingBox();x0,y0=mm(bb.GetX()),mm(bb.GetY());x1,y1=x0+mm(bb.GetWidth()),y0+mm(bb.GetHeight())
  rects.append((x0,y0,x1,y1))
def segd(px,py,x1,y1,x2,y2):
 dx=x2-x1;dy=y2-y1;L2=dx*dx+dy*dy
 if L2==0: return math.hypot(px-x1,py-y1)
 t=max(0,min(1,((px-x1)*dx+(py-y1)*dy)/L2));return math.hypot(px-(x1+t*dx),py-(y1+t*dy))
def rectd(px,py,x0,y0,x1,y1):
 dx=max(x0-px,0,px-x1);dy=max(y0-py,0,py-y1);return math.hypot(dx,dy)
def inside(x,y): return poly.Contains(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y)))
gpts=[]
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA) and t.GetNetname()=='GND':
  q=t.GetPosition();gpts.append((mm(q.x),mm(q.y),True))
for fp in b.GetFootprints():
 for p in fp.Pads():
  if p.GetNetname()!='GND' or not p.IsOnLayer(pcbnew.F_Cu): continue
  bb=p.GetBoundingBox();x0,y0=mm(bb.GetX()),mm(bb.GetY());x1,y1=x0+mm(bb.GetWidth()),y0+mm(bb.GetHeight())
  pth=p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH,pcbnew.PAD_ATTRIB_NPTH)
  gpts.append(((x0+x1)/2,(y0+y1)/2,pth))
plan=[]
for i in range(poly.OutlineCount()):
 o=poly.Outline(i);pts=[(mm(o.CPoint(k).x),mm(o.CPoint(k).y)) for k in range(o.PointCount())]
 xs=[p[0] for p in pts];ys=[p[1] for p in pts]
 a=0
 for (x1,y1),(x2,y2) in zip(pts,pts[1:]+pts[:1]): a+=x1*y2-x2*y1
 area=abs(a)/2;x0,y0,x1,y1=min(xs),min(ys),max(xs),max(ys)
 found=[(x,y,th) for x,y,th in gpts if x0-.1<=x<=x1+.1 and y0-.1<=y<=y1+.1 and inside(x,y)]
 if any(th for _,_,th in found): continue
 best=(-1,None,None);step=0.025
 ny=int((y1-y0)/step)+1; nx=int((x1-x0)/step)+1
 for iy in range(ny):
  y=y0+iy*step
  for ix in range(nx):
   x=x0+ix*step
   if not inside(x,y): continue
   d=99
   for xa,ya,xb,yb,r in segs:
    if max(xa,xb)<x-3 or min(xa,xb)>x+3 or max(ya,yb)<y-3 or min(ya,yb)>y+3: continue
    q=segd(x,y,xa,ya,xb,yb)-r
    if q<d: d=q
   for cx,cy,r in circ:
    if abs(cx-x)>3 or abs(cy-y)>3: continue
    q=math.hypot(x-cx,y-cy)-r
    if q<d: d=q
   for rx0,ry0,rx1,ry1 in rects:
    if rx1<x-3 or rx0>x+3 or ry1<y-3 or ry0>y+3: continue
    q=rectd(x,y,rx0,ry0,rx1,ry1)
    if q<d: d=q
   if d>best[0]: best=(d,x,y)
 plan.append((i,round(area,2),round(best[0],3),round(best[1],2),round(best[2],2)))
print('plan')
for row in sorted(plan,key=lambda z:-z[2]): print(row)
