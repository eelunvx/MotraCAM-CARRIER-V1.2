import pcbnew,math,os,heapq,numpy as np
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
zf=[z for z in b.Zones() if z.GetZoneName()=='GND_plane_F'][0];zi=[z for z in b.Zones() if z.GetZoneName()=='GND_plane'][0]
pf=zf.GetFilledPolysList(pcbnew.F_Cu);pi=zi.GetFilledPolysList(pcbnew.In1_Cu)
g=b.FindNet('GND')
gvias=[(mm(t.GetPosition().x),mm(t.GetPosition().y)) for t in b.GetTracks() if isinstance(t,pcbnew.PCB_VIA) and t.GetNetname()=='GND']
no_via=[i for i in range(pf.OutlineCount()) if not any(pf.COutline(i).PointInside(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))) for x,y in gvias)]
idx=int(os.environ['ISLAND']); GPM=float(os.environ.get('GPM','0.38'))
print('no_via',no_via,'target',idx,flush=True)
o=pf.COutline(idx); bb=o.BBox(); bx0=mm(bb.GetX());by0=mm(bb.GetY());bx1=mm(bb.GetRight());by1=mm(bb.GetBottom())
# GND pads in island
gpads=[]
for fp in b.GetFootprints():
 for p in fp.Pads():
  if p.GetNetname()!='GND': continue
  pos=p.GetPosition();x=mm(pos.x);y=mm(pos.y)
  if o.PointInside(pcbnew.VECTOR2I(pos.x,pos.y)):
   b2=p.GetBoundingBox();gpads.append((fp.GetReference()+'.'+p.GetNumber(),x,y,mm(b2.GetX()),mm(b2.GetY()),mm(b2.GetRight()),mm(b2.GetBottom())))
print('island bbox',bx0,by0,bx1,by1,'pads',[(q[0],round(q[1],2),round(q[2],2)) for q in gpads],flush=True)
# collect non-GND copper objects
pads=[];vias=[];trks=[]
for fp in b.GetFootprints():
 for p in fp.Pads():
  if p.GetNetname()=='GND': continue
  bb2=p.GetBoundingBox(); pads.append((mm(bb2.GetX()),mm(bb2.GetY()),mm(bb2.GetRight()),mm(bb2.GetBottom()),p.GetNetname()))
for t in b.GetTracks():
 if t.GetNetname()=='GND': continue
 if isinstance(t,pcbnew.PCB_VIA):
  pos=t.GetPosition();vias.append((mm(pos.x),mm(pos.y),mm(t.GetWidth(pcbnew.F_Cu))/2,t.GetNetname()))
 elif t.GetLayer() in (pcbnew.F_Cu,pcbnew.B_Cu):
  s=t.GetStart();e=t.GetEnd();trks.append((mm(s.x),mm(s.y),mm(e.x),mm(e.y),mm(t.GetWidth())/2,t.GetLayer(),t.GetNetname()))
def pt_rect_dist(x,y,x0,y0,x1,y1):
 dx=max(x0-x,0,x-x1);dy=max(y0-y,0,y-y1);return math.hypot(dx,dy)
def pt_seg_dist(px,py,x1,y1,x2,y2):
 dx=x2-x1;dy=y2-y1;L2=dx*dx+dy*dy
 if L2<1e-12: return math.hypot(px-x1,py-y1)
 t=max(0,min(1,((px-x1)*dx+(py-y1)*dy)/L2));return math.hypot(px-(x1+t*dx),py-(y1+t*dy))
def via_ok(x,y):
 if x<0.8 or x>79.2 or y<0.8 or y>79.2: return False
 for (x0,y0,x1,y1,n) in pads:
  if pt_rect_dist(x,y,x0,y0,x1,y1) < 0.48: return False
 for (_,px,py,px0,py0,px1,py1) in gpads:
  if pt_rect_dist(x,y,px0,py0,px1,py1) < GPM: return False
 for (vx,vy,r,n) in vias:
  if math.hypot(x-vx,y-vy) < 0.25+r+0.22: return False
 for (x1,y1,x2,y2,r,L,n) in trks:
  if pt_seg_dist(x,y,x1,y1,x2,y2) < 0.25+r+0.22: return False
 return True
# search via candidates around island bbox expanded up to 4mm on 0.25 grid
cands=[]
for ix in range(int((bx0-4)/0.25),int((bx1+4)/0.25)+1):
 for iy in range(int((by0-4)/0.25),int((by1+4)/0.25)+1):
  x=ix*0.25;y=iy*0.25
  if via_ok(x,y):
   d=min(math.hypot(x-px,y-py) for _,px,py,*_ in gpads)
   if d<6: cands.append((d,x,y))
cands.sort()
print('via candidates',len(cands),cands[:10],flush=True)
# A* on 0.1 grid from pad centers to candidate via points
S=10;M=int(81*S)
obs=np.zeros((M,M),bool)
def rect(arr,x0,y0,x1,y1):
 a=max(0,int(math.floor(x0*S-1e-9)));c=min(M-1,int(math.ceil(x1*S+1e-9)));e=max(0,int(math.floor(y0*S-1e-9)));f=min(M-1,int(math.ceil(y1*S+1e-9)))
 if a<=c and e<=f: arr[e:f+1,a:c+1]=1
def disk(arr,x,y,r):
 a=max(0,int(math.floor((x-r)*S)));c=min(M-1,int(math.ceil((x+r)*S)));e=max(0,int(math.floor((y-r)*S)));f=min(M-1,int(math.ceil((y+r)*S)))
 if a>c or e>f:return
 yy,xx=np.ogrid[e:f+1,a:c+1];m=(xx/float(S)-x)**2+(yy/float(S)-y)**2<=r*r+1e-9
 arr[e:f+1,a:c+1][m]=1
for (x0,y0,x1,y1,n) in pads: rect(obs,x0-0.32,y0-0.32,x1+0.32,y1+0.32)
for (vx,vy,r,n) in vias: disk(obs,vx,vy,r+0.32)
for (x1,y1,x2,y2,r,L,n) in trks:
 if L!=pcbnew.F_Cu: continue
 # sample segment
 dd=math.hypot(x2-x1,y2-y1);nn=max(1,int(dd*S)+1)
 for i in range(nn+1):
  t=i/nn; disk(obs,x1+(x2-x1)*t,y1+(y2-y1)*t,r+0.32)
# mark board edge
for i in range(M):
 for j in range(M):
  if i<8 or j<8 or i>M-9 or j>M-9: obs[j,i]=1
# GND pads/tracks/zones untouched; but own island exists. Tracks GND ignored.
def astar(src,tgt):
 # src,tgt tuple(x,y)
 sx=int(round(src[0]*S));sy=int(round(src[1]*S));tx=int(round(tgt[0]*S));ty=int(round(tgt[1]*S))
 # allow start if obs at start? pad center may be in own pad; start forced
 INF=1<<30;dist={};prev={};h=[(abs(sx-tx)+abs(sy-ty),0,sx,sy)];dist[(sx,sy)]=0;exp=0
 while h:
  f,d,x,y=heapq.heappop(h)
  if d!=dist.get((x,y)):continue
  if (x,y)==(tx,ty):break
  exp+=1
  if exp>300000:return None
  for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
   nx,ny=x+dx,y+dy
   if nx<8 or ny<8 or nx>M-9 or ny>M-9:continue
   if (nx,ny)!=(tx,ty) and obs[ny,nx]:continue
   nd=d+1
   if nd<dist.get((nx,ny),INF):
    dist[(nx,ny)]=nd;prev[(nx,ny)]=(x,y);heapq.heappush(h,(nd+abs(nx-tx)+abs(ny-ty),nd,nx,ny))
 if (tx,ty) not in dist:return None
 p=[(tx,ty)];s=(tx,ty)
 while s in prev: s=prev[s];p.append(s)
 return [(x/float(S),y/float(S)) for x,y in p[::-1]]
best=None
for (d,cx,cy) in cands[:80]:
 for (_,px,py,*_) in gpads:
  path=astar((px,py),(cx,cy))
  if path:
   L=len(path)/float(S)
   score=L+0.2*d
   if best is None or score<best[0]: best=(score,cx,cy,px,py,path,d)
   break
print('best',None if best is None else (round(best[0],2),best[1],best[2],best[3],best[4],round(best[6],2),len(best[5])),flush=True)
if best:
 _,cx,cy,px,py,path,dd=best
 v=pcbnew.PCB_VIA(b);v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(cx),pcbnew.FromMM(cy)));v.SetWidth(pcbnew.FromMM(0.5));v.SetDrill(pcbnew.FromMM(0.3));v.SetNet(g);v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu);b.Add(v)
 # simplify path to endpoints and turns
 pts=[path[0]]
 for i in range(1,len(path)-1):
  a=path[i-1];bb2=path[i];c=path[i+1]
  if abs((bb2[0]-a[0])*(c[1]-bb2[1])-(bb2[1]-a[1])*(c[0]-bb2[0]))>1e-6: pts.append(bb2)
 pts.append(path[-1])
 for a,c in zip(pts,pts[1:]):
  t=pcbnew.PCB_TRACK(b);t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[0]),pcbnew.FromMM(a[1])));t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(c[0]),pcbnew.FromMM(c[1])));t.SetWidth(pcbnew.FromMM(0.2));t.SetLayer(pcbnew.F_Cu);t.SetNet(g);b.Add(t)
 pcbnew.ZONE_FILLER(b).Fill(b.Zones())
 pcbnew.SaveBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb',b)
 print('SAVED via',cx,cy,'from',px,py,'segs',len(pts)-1)
