import pcbnew,math,collections
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
X0,X1,Y0,Y1=48.0,61.5,7.0,27.0; G=0.2; W=int((X1-X0)/G)+1; H=int((Y1-Y0)/G)+1; MARG=0.30
def distseg(px,py,x1,y1,x2,y2):
 dx=x2-x1;dy=y2-y1
 if dx==0 and dy==0:return math.hypot(px-x1,py-y1)
 t=max(0,min(1,((px-x1)*dx+(py-y1)*dy)/(dx*dx+dy*dy)));return math.hypot(px-(x1+t*dx),py-(y1+t*dy))
segs=[];boxes=[];circles=[];fboxes=[];fsegs=[];fcircles=[]
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA):
  p=t.GetPosition();x,y,rr=mm(p.x),mm(p.y),mm(t.GetWidth())/2
  if t.GetNetname()!='COMP_BUCK': circles.append((x,y,rr)); fcircles.append((x,y,rr))
 else:
  s=t.GetStart();e=t.GetEnd(); x1,y1,x2,y2=mm(s.x),mm(s.y),mm(e.x),mm(e.y);rr=mm(t.GetWidth())/2
  if t.GetLayer()==pcbnew.B_Cu: segs.append((x1,y1,x2,y2,rr))
  if t.GetLayer()==pcbnew.F_Cu and t.GetNetname()!='COMP_BUCK': fsegs.append((x1,y1,x2,y2,rr))
for fp in b.GetFootprints():
 for p in fp.Pads():
  if p.GetNetname()=='COMP_BUCK': continue
  bb=p.GetBoundingBox(); ax,ay,aw,ah=mm(bb.GetX()),mm(bb.GetY()),mm(bb.GetWidth()),mm(bb.GetHeight())
  if p.IsOnLayer(pcbnew.B_Cu): boxes.append((ax,ay,ax+aw,ay+ah))
  if p.IsOnLayer(pcbnew.F_Cu): fboxes.append((ax,ay,ax+aw,ay+ah))
zpolysB=[z.GetFilledPolysList(pcbnew.B_Cu) for z in b.Zones() if z.GetLayer()==pcbnew.B_Cu and z.GetNetname()!='COMP_BUCK']
obs=bytearray(W*H)
for yi in range(H):
 y=Y0+yi*G
 for xi in range(W):
  x=X0+xi*G; bad=False
  for cx,cy,cr in circles:
   if abs(x-cx)<cr+MARG and abs(y-cy)<cr+MARG and math.hypot(x-cx,y-cy)<=cr+MARG: bad=True;break
  if not bad:
   for x1,y1,x2,y2,r in segs:
    if min(x1,x2)-1>x or max(x1,x2)+1<x or min(y1,y2)-1>y or max(y1,y2)+1<y: continue
    if distseg(x,y,x1,y1,x2,y2)<=r+MARG: bad=True;break
  if not bad:
   for ax,ay,bx,by in boxes:
    if x>=ax-MARG and x<=bx+MARG and y>=ay-MARG and y<=by+MARG: bad=True;break
  if not bad:
   pt=pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
   if any(zp.Contains(pt) for zp in zpolysB): bad=True
  if bad: obs[yi*W+xi]=1
def fclear(x,y):
 d=9
 for cx,cy,cr in fcircles: d=min(d,math.hypot(x-cx,y-cy)-cr)
 for x1,y1,x2,y2,r in fsegs: d=min(d,distseg(x,y,x1,y1,x2,y2)-r)
 for ax,ay,bx,by in fboxes:
  dx=max(ax-x,0,x-bx);dy=max(ay-y,0,y-by);d=min(d,math.hypot(dx,dy))
 return d
sx,sy=int(round((59.3-X0)/G)),int(round((8.4-Y0)/G)); print('start',sx,sy,'obs',obs[sy*W+sx])
dq=collections.deque([sx+sy*W]); prev={sx+sy*W:None}; cands=[]
while dq:
 u=dq.popleft(); xi=u%W; yi=u//W; x=X0+xi*G; y=Y0+yi*G
 if 51<=x<=57 and 17.5<=y<=26:
  fc=fclear(x,y)
  if fc>=0.46: cands.append((round(math.hypot(x-53.88,y-22.355),2),round(fc,3),round(x,2),round(y,2),u))
 for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
  vx,vy=xi+dx,yi+dy
  if 0<=vx<W and 0<=vy<H:
   v=vx+vy*W
   if v not in prev and not obs[v]: prev[v]=u; dq.append(v)
xs=[X0+(i%W)*G for i in prev]; ys=[Y0+(i//W)*G for i in prev]; print('reachable',len(prev),'bbox',min(xs),max(xs),min(ys),max(ys))
print('near R6 cands',len(cands)); cands.sort(); print(cands[:15])
for c in cands[:3]:
 u=c[4]; path=[]
 while u is not None: path.append((round(X0+(u%W)*G,2),round(Y0+(u//W)*G,2))); u=prev[u]
 path=path[::-1]; simp=[path[0]]; last=None
 for a,cc in zip(path,path[1:]):
  d=(round(cc[0]-a[0],2),round(cc[1]-a[1],2))
  if last is not None and d!=last: simp.append(a)
  last=d
 simp.append(path[-1]); print('cand',c[:4],'corners',len(simp),simp[:50])
