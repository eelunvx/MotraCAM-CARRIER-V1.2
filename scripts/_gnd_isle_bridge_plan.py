import pcbnew,math,heapq
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
z=[z for z in b.Zones() if z.GetNetname()=='GND' and z.IsOnLayer(pcbnew.F_Cu)][0]
poly=z.GetFilledPolysList(pcbnew.F_Cu)
# all polygons point lists & spatial bbox
isles=[]
for i in range(poly.OutlineCount()):
 o=poly.Outline(i);pts=[(mm(o.CPoint(k).x),mm(o.CPoint(k).y)) for k in range(o.PointCount())]
 xs=[p[0] for p in pts];ys=[p[1] for p in pts];a=0
 for (x1,y1),(x2,y2) in zip(pts,pts[1:]+pts[:1]): a+=x1*y2-x2*y1
 isles.append((i,abs(a)/2,min(xs),min(ys),max(xs),max(ys),pts))
def pip(x,y,pts):
 c=False;j=len(pts)-1
 for i in range(len(pts)):
  xi,yi=pts[i];xj,yj=pts[j]
  if ((yi>y)!=(yj>y)) and x<(xj-xi)*(y-yi)/(yj-yi)+xi: c=not c
  j=i
 return c
# obstacles
segs=[];circ=[];rects=[];gvias=[];gpth=[]
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition();x,y,r=mm(q.x),mm(q.y),mm(t.GetWidth())/2
  if t.GetNetname()=='GND': gvias.append((x,y,r))
  else: circ.append((x,y,r))
 else:
  if t.GetNetname()=='GND': continue
  if t.GetLayer() not in (pcbnew.F_Cu,pcbnew.B_Cu): continue
  s=t.GetStart();e=t.GetEnd();segs.append((mm(s.x),mm(s.y),mm(e.x),mm(e.y),mm(t.GetWidth())/2))
for fp in b.GetFootprints():
 for p in fp.Pads():
  bb=p.GetBoundingBox();x0,y0=mm(bb.GetX()),mm(bb.GetY());x1,y1=x0+mm(bb.GetWidth()),y0+mm(bb.GetHeight())
  if p.GetNetname()=='GND':
   if p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH,pcbnew.PAD_ATTRIB_NPTH): gpth.append((x0,y0,x1,y1))
  else: rects.append((x0,y0,x1,y1))
def segd(px,py,x1,y1,x2,y2):
 dx=x2-x1;dy=y2-y1;L2=dx*dx+dy*dy
 if L2==0: return math.hypot(px-x1,py-y1)
 t=max(0,min(1,((px-x1)*dx+(py-y1)*dy)/L2));return math.hypot(px-(x1+t*dx),py-(y1+t*dy))
def rectd(px,py,x0,y0,x1,y1):
 dx=max(x0-px,0,px-x1);dy=max(y0-py,0,py-y1);return math.hypot(dx,dy)
def clearance(x,y):
 d=99
 for xa,ya,xb,yb,r in segs:
  if max(xa,xb)<x-2 or min(xa,xb)>x+2 or max(ya,yb)<y-2 or min(ya,yb)>y+2: continue
  q=segd(x,y,xa,ya,xb,yb)-r
  if q<d:d=q
 for cx,cy,r in circ:
  if abs(cx-x)>2 or abs(cy-y)>2: continue
  q=math.hypot(x-cx,y-cy)-r
  if q<d:d=q
 for rx0,ry0,rx1,ry1 in rects:
  if rx1<x-2 or rx0>x+2 or ry1<y-2 or ry0>y+2: continue
  q=rectd(x,y,rx0,ry0,rx1,ry1)
  if q<d:d=q
 return d
def is_target(x,y,cur_i,cur_pts):
 # inside another island
 for i,area,x0,y0,x1,y1,pts in isles:
  if i==cur_i: continue
  if x0-.1<=x<=x1+.1 and y0-.1<=y<=y1+.1 and pip(x,y,pts): return True
 # GND via pad
 for gx,gy,r in gvias:
  if math.hypot(x-gx,y-gy)<=r+0.05: return True
 # GND PTH pad rect
 for x0,y0,x1,y1 in gpth:
  if x0-.05<=x<=x1+.05 and y0-.05<=y<=y1+.05: return True
 return False
cases=[(2,29.57,75.6),(40,23.87,24.63),(8,15.37,70.71)]
W=0.15;half=W/2;clr=0.2
for idx,sx,sy in cases:
 isl=[q for q in isles if q[0]==idx][0];pts=isl[6]
 # A*
 step=0.05;R=4.0
 def key(x,y): return (round(x/step),round(y/step))
 # restrict local
 x0=sx-R;y0=sy-R
 def toxy(k): return (round(k[0]*step,3),round(k[1]*step,3))
 start=key(sx,sy)
 pq=[(0,0,start)];g={start:0};par={start:None}
 found=None;exp=0
 req=clr+half
 while pq:
  f,cost,k=heapq.heappop(pq)
  if cost>g.get(k,1e9): continue
  exp+=1
  if exp>400000: break
  x,y=toxy(k)
  if exp>1 and is_target(x,y,idx,pts): found=k;break
  for dx in (-1,0,1):
   for dy in (-1,0,1):
    if dx==0 and dy==0: continue
    nk=(k[0]+dx,k[1]+dy);nx,ny=toxy(nk)
    if abs(nx-sx)>R or abs(ny-sy)>R: continue
    if clearance(nx,ny)<req: continue
    nc=cost+math.hypot(dx,dy)*step
    if nc<g.get(nk,1e9):
     g[nk]=nc;par[nk]=k;heapq.heappush(pq,(nc+math.hypot(nx-sx,ny-sy),nc,nk))
 if not found: print('CASE',idx,'NO PATH exp',exp);continue
 # reconstruct simplified
 path=[];k=found
 while k is not None: path.append(toxy(k));k=par[k]
 path=path[::-1]
 print('CASE',idx,'FOUND steps',len(path),'len',round(g[found],2),'start',path[0],'end',path[-1],'exp',exp)
 # print waypoints every 20 cells and corners
 simp=[path[0]]
 for a,b_,c in zip(path,path[1:],path[2:]):
  if abs((b_[0]-a[0])*(c[1]-b_[1])-(b_[1]-a[1])*(c[0]-b_[0]))>1e-9: simp.append(b_)
 simp.append(path[-1]);print('waypoints',len(simp),simp[:12],'...',simp[-5:])
