import pcbnew,math
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); mm=pcbnew.ToMM; F=pcbnew.F_Cu
z=[zz for zz in b.Zones() if zz.GetZoneName()=='GND_plane_F'][0]; ps=z.GetFilledPolysList(F)
target=None
for i in range(ps.OutlineCount()):
 ch=ps.Outline(i); p2=[(mm(ch.CPoint(k).x),mm(ch.CPoint(k).y)) for k in range(ch.PointCount())]
 xs=[q[0] for q in p2]; ys=[q[1] for q in p2]
 if abs(min(xs)-29.2)<0.2 and abs(min(ys)-75.4)<0.2: target=p2; break
print('target pts',len(target) if target else None)
pads=[];segs=[];vias=[];holes=[]
for fp in b.GetFootprints():
 for p in fp.Pads():
  if p.GetNetname()=='GND':
   if p.GetDrillSize().x>0:
    q=p.GetPosition(); holes.append((mm(q.x),mm(q.y),mm(max(p.GetDrillSize().x,p.GetDrillSize().y))/2))
   continue
  bb=p.GetBoundingBox(); pads.append((mm(bb.GetX()),mm(bb.GetY()),mm(bb.GetX()+bb.GetWidth()),mm(bb.GetY()+bb.GetHeight())))
  if p.GetDrillSize().x>0:
   q=p.GetPosition(); holes.append((mm(q.x),mm(q.y),mm(max(p.GetDrillSize().x,p.GetDrillSize().y))/2))
for t in b.GetTracks():
 if t.GetNetname()=='GND': continue
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition(); x,y=mm(q.x),mm(q.y); r=0.25; vias.append((x,y,r)); holes.append((x,y,mm(t.GetDrill())/2))
 else:
  s=t.GetStart(); e=t.GetEnd(); segs.append((mm(s.x),mm(s.y),mm(e.x),mm(e.y),mm(t.GetWidth())/2))
def sd(px,py,x1,y1,x2,y2):
 dx=x2-x1;dy=y2-y1;L=dx*dx+dy*dy
 if L==0:return math.hypot(px-x1,py-y1)
 t=max(0,min(1,((px-x1)*dx+(py-y1)*dy)/L));return math.hypot(px-(x1+t*dx),py-(y1+t*dy))
def rd(px,py,x0,y0,x1,y1):
 dx=max(x0-px,0,px-x1);dy=max(y0-py,0,py-y1);return math.hypot(dx,dy)
def inside(x,y,p2):
 ins=False;n=len(p2)
 for j in range(n):
  x1,y1=p2[j];x2,y2=p2[(j+1)%n]
  if ((y1>y)!=(y2>y)) and x < (x2-x1)*(y-y1)/(y2-y1)+x1: ins=not ins
 return ins
def clear(x,y):
 v=1e9
 for x0,y0,x1,y1 in pads:
  if x0-1<=x<=x1+1 and y0-1<=y<=y1+1: v=min(v,rd(x,y,x0,y0,x1,y1))
 for x1,y1,x2,y2,r in segs:
  if min(x1,x2)-1<=x<=max(x1,x2)+1 and min(y1,y2)-1<=y<=max(y1,y2)+1: v=min(v,sd(x,y,x1,y1,x2,y2)-r)
 for vx,vy,r in vias:
  if abs(x-vx)<1.5 and abs(y-vy)<1.5: v=min(v,math.hypot(x-vx,y-vy)-r)
 for hx,hy,r in holes:
  if abs(x-hx)<1.5 and abs(y-hy)<1.5: v=min(v,math.hypot(x-hx,y-hy)-r-0.1)
 return v
xs=[q[0] for q in target]; ys=[q[1] for q in target]
best=(-1,None)
for ky in range(int((max(ys)-min(ys))/0.04)+1):
 y=min(ys)+0.02+ky*0.04
 for kx in range(int((max(xs)-min(xs))/0.04)+1):
  x=min(xs)+0.02+kx*0.04
  if inside(x,y,target):
   c=clear(x,y)
   if c>best[0]: best=(c,(round(x,2),round(y,2)))
print('best clearance',round(best[0],3),best[1])
