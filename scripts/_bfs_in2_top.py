import pcbnew,math,collections
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
X0,X1,Y0,Y1=1.0,84.5,1.0,80.5; G=0.25; W=int((X1-X0)/G)+1; H=int((Y1-Y0)/G)+1; MARG=0.35
obs=bytearray(W*H)
def distseg(px,py,x1,y1,x2,y2):
 dx=x2-x1;dy=y2-y1
 if dx==0 and dy==0:return math.hypot(px-x1,py-y1)
 t=max(0,min(1,((px-x1)*dx+(py-y1)*dy)/(dx*dx+dy*dy)));return math.hypot(px-(x1+t*dx),py-(y1+t*dy))
segs=[];boxes=[];circles=[]
for t in b.GetTracks():
 if t.GetNetname()=='CM0_3V3': continue
 if isinstance(t,pcbnew.PCB_VIA):
  p=t.GetPosition(); circles.append((mm(p.x),mm(p.y),mm(t.GetWidth())/2))
 elif t.GetLayer()==pcbnew.In2_Cu:
  s=t.GetStart();e=t.GetEnd(); segs.append((mm(s.x),mm(s.y),mm(e.x),mm(e.y),mm(t.GetWidth())/2))
for fp in b.GetFootprints():
 for p in fp.Pads():
  if p.GetNetname()=='CM0_3V3': continue
  if p.GetAttribute()==pcbnew.PAD_ATTRIB_NPTH or p.GetDrillSize().x>0:
   bb=p.GetBoundingBox(); ax,ay,aw,ah=mm(bb.GetX()),mm(bb.GetY()),mm(bb.GetWidth()),mm(bb.GetHeight()); boxes.append((ax,ay,ax+aw,ay+ah))
# zone masks other net on In2, dilate 2 cells
zmask=bytearray(W*H); zpolys=[]; cm0poly=None
for z in b.Zones():
 if z.GetLayer()!=pcbnew.In2_Cu or not z.GetNetname(): continue
 zp=z.GetFilledPolysList(pcbnew.In2_Cu)
 if z.GetNetname()=='CM0_3V3': cm0poly=zp; continue
 zpolys.append(zp)
for yi in range(H):
 y=Y0+yi*G
 for xi in range(W):
  pt=pcbnew.VECTOR2I(pcbnew.FromMM(X0+xi*G),pcbnew.FromMM(y))
  if any(zp.Contains(pt) for zp in zpolys): zmask[yi*W+xi]=1
for yi in range(H):
 for xi in range(W):
  if zmask[yi*W+xi]:
   for dy in (-2,-1,0,1,2):
    for dx in (-2,-1,0,1,2):
     nx,ny=xi+dx,yi+dy
     if 0<=nx<W and 0<=ny<H: obs[ny*W+nx]=1
# marks
for yi in range(H):
 y=Y0+yi*G
 for xi in range(W):
  if obs[yi*W+xi]: continue
  x=X0+xi*G; bad=False
  for cx,cy,cr in circles:
   if abs(x-cx)<cr+MARG and abs(y-cy)<cr+MARG and math.hypot(x-cx,y-cy)<=cr+MARG: bad=True;break
  if not bad:
   for x1,y1,x2,y2,r in segs:
    if min(x1,x2)-MARG-1>x or max(x1,x2)+MARG+1<x or min(y1,y2)-MARG-1>y or max(y1,y2)+MARG+1<y: continue
    if distseg(x,y,x1,y1,x2,y2)<=r+MARG: bad=True;break
  if not bad:
   for ax,ay,bx,by in boxes:
    if x>=ax-MARG and x<=bx+MARG and y>=ay-MARG and y<=by+MARG: bad=True;break
  if bad: obs[yi*W+xi]=1
sx,sy=int(round((30-X0)/G)),int(round((26-Y0)/G)); print('startobs',obs[sy*W+sx],sx,sy)
targets=set()
for yi in range(H):
 y=Y0+yi*G
 for xi in range(W):
  x=X0+xi*G
  if 64<=x<=72 and 23<=y<=28.5:
   pt=pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
   if cm0poly and cm0poly.Contains(pt) and not obs[yi*W+xi]: targets.add(xi+yi*W)
print('targets',len(targets))
dq=collections.deque([sx+sy*W]); prev={sx+sy*W:None}; end=None
while dq:
 u=dq.popleft()
 if u in targets: end=u;break
 xi=u%W; yi=u//W
 for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
  vx,vy=xi+dx,yi+dy
  if 0<=vx<W and 0<=vy<H:
   v=vx+vy*W
   if v not in prev and not obs[v]: prev[v]=u; dq.append(v)
print('end',end,'visited',len(prev))
if end is not None:
 path=[];u=end
 while u is not None: path.append((X0+(u%W)*G,Y0+(u//W)*G)); u=prev[u]
 path=path[::-1]
 # compress collinear
 simp=[path[0]]; last=None
 for a,c in zip(path,path[1:]):
  d=(round(c[0]-a[0],2),round(c[1]-a[1],2))
  if last is not None and d!=last: simp.append(a)
  last=d
 simp.append(path[-1]); print('npts',len(path),'corners',len(simp)); print(simp[:80])
 open('audit/_bfs_in2_path.txt','w').write(repr(simp))
