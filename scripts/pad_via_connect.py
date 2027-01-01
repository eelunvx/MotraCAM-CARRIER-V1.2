import pcbnew,math,os,heapq,numpy as np
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
NET=os.environ['NET'];REF=os.environ['REF'];PNUM=os.environ.get('PAD','1');MAXR=float(os.environ.get('MAXR','2.5'))
fp=b.FindFootprintByReference(REF);pad=fp.FindPadByNumber(PNUM)
if pad.GetNetname()!=NET: raise SystemExit('net mismatch '+pad.GetNetname())
px0,py0=mm(pad.GetPosition().x),mm(pad.GetPosition().y)
pads=[];gpads=[];vias=[];trks=[]
for f in b.GetFootprints():
 for p in f.Pads():
  bb=p.GetBoundingBox();x0,y0,x1,y1=mm(bb.GetX()),mm(bb.GetY()),mm(bb.GetRight()),mm(bb.GetBottom());n=p.GetNetname()
  if n==NET: gpads.append((f.GetReference()+'.'+p.GetNumber(),x0,y0,x1,y1))
  else: pads.append((x0,y0,x1,y1,n))
for t in b.GetTracks():
 n=t.GetNetname()
 if n==NET: continue
 if isinstance(t,pcbnew.PCB_VIA):
  pos=t.GetPosition();vias.append((mm(pos.x),mm(pos.y),mm(t.GetWidth(pcbnew.F_Cu))/2,n))
 else:
  s=t.GetStart();e=t.GetEnd();trks.append((mm(s.x),mm(s.y),mm(e.x),mm(e.y),mm(t.GetWidth())/2,t.GetLayer(),n))
def prd(x,y,x0,y0,x1,y1):
 dx=max(x0-x,0,x-x1);dy=max(y0-y,0,y-y1);return math.hypot(dx,dy)
def psd(px,py,x1,y1,x2,y2):
 dx=x2-x1;dy=y2-y1;L2=dx*dx+dy*dy
 if L2<1e-12:return math.hypot(px-x1,py-y1)
 t=max(0,min(1,((px-x1)*dx+(py-y1)*dy)/L2));return math.hypot(px-(x1+t*dx),py-(y1+t*dy))
def via_ok(x,y):
 if x<0.8 or x>79.2 or y<0.8 or y>79.2:return False
 for (x0,y0,x1,y1,n) in pads:
  if prd(x,y,x0,y0,x1,y1)<0.48:return False
 for (_,x0,y0,x1,y1) in gpads:
  if prd(x,y,x0,y0,x1,y1)<0.38:return False
 for (vx,vy,r,n) in vias:
  if math.hypot(x-vx,y-vy)<0.25+r+0.22:return False
 for (x1,y1,x2,y2,r,L,n) in trks:
  if psd(x,y,x1,y1,x2,y2)<0.25+r+0.22:return False
 return True
cands=[]
for ix in range(int(math.floor((px0-MAXR)/0.25)),int(math.ceil((px0+MAXR)/0.25))+1):
 for iy in range(int(math.floor((py0-MAXR)/0.25)),int(math.ceil((py0+MAXR)/0.25))+1):
  x=ix*0.25;y=iy*0.25;d=math.hypot(x-px0,y-py0)
  if 0.4<d<=MAXR and via_ok(x,y):cands.append((d,x,y))
cands.sort();print('cands',len(cands),cands[:6],flush=True)
# A* on 0.1 grid, F.Cu other-net obstacles expanded 0.32, ignore own net copper
S=10;M=int(81*S);obs=np.zeros((M,M),bool)
def rect(arr,x0,y0,x1,y1):
 a=max(0,int(math.floor(x0*S-1e-9)));c=min(M-1,int(math.ceil(x1*S+1e-9)));e=max(0,int(math.floor(y0*S-1e-9)));f=min(M-1,int(math.ceil(y1*S+1e-9)))
 if a<=c and e<=f:arr[e:f+1,a:c+1]=1
def disk(arr,x,y,r):
 a=max(0,int(math.floor((x-r)*S)));c=min(M-1,int(math.ceil((x+r)*S)));e=max(0,int(math.floor((y-r)*S)));f=min(M-1,int(math.ceil((y+r)*S)))
 if a>c or e>f:return
 yy,xx=np.ogrid[e:f+1,a:c+1];m=(xx/float(S)-x)**2+(yy/float(S)-y)**2<=r*r+1e-9;arr[e:f+1,a:c+1][m]=1
for (x0,y0,x1,y1,n) in pads:rect(obs,x0-0.32,y0-0.32,x1+0.32,y1+0.32)
for (vx,vy,r,n) in vias:disk(obs,vx,vy,r+0.32)
for (x1,y1,x2,y2,r,L,n) in trks:
 if L!=pcbnew.F_Cu:continue
 dd=math.hypot(x2-x1,y2-y1);nn=max(1,int(dd*S)+1)
 for i in range(nn+1):
  t=i/nn;disk(obs,x1+(x2-x1)*t,y1+(y2-y1)*t,r+0.32)
def astar(sx0,sy0,tx0,ty0):
 sx=int(round(sx0*S));sy=int(round(sy0*S));tx=int(round(tx0*S));ty=int(round(ty0*S))
 INF=1<<30;dist={(sx,sy):0};prev={};h=[(abs(sx-tx)+abs(sy-ty),0,sx,sy)];exp=0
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
 while s in prev:s=prev[s];p.append(s)
 return [(x/float(S),y/float(S)) for x,y in p[::-1]]
best=None
for (d,cx,cy) in cands:
 path=astar(px0,py0,cx,cy)
 if path:
  L=len(path)/float(S);score=L+0.2*d
  if best is None or score<best[0]:best=(score,cx,cy,path)
print('best',None if best is None else (round(best[0],2),best[1],best[2],round(best[0],2)),flush=True)
if best:
 _,cx,cy,path=best
 v=pcbnew.PCB_VIA(b);v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(cx),pcbnew.FromMM(cy)));v.SetWidth(pcbnew.FromMM(0.5));v.SetDrill(pcbnew.FromMM(0.3));v.SetNet(pad.GetNet());v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu);b.Add(v)
 pts=[path[0]]
 for i in range(1,len(path)-1):
  a=path[i-1];bb2=path[i];c=path[i+1]
  if abs((bb2[0]-a[0])*(c[1]-bb2[1])-(bb2[1]-a[1])*(c[0]-bb2[0]))>1e-6:pts.append(bb2)
 pts.append(path[-1])
 for a,c in zip(pts,pts[1:]):
  if abs(a[0]-c[0])<1e-6 and abs(a[1]-c[1])<1e-6:continue
  t=pcbnew.PCB_TRACK(b);t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[0]),pcbnew.FromMM(a[1])));t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(c[0]),pcbnew.FromMM(c[1])));t.SetWidth(pcbnew.FromMM(0.2));t.SetLayer(pcbnew.F_Cu);t.SetNet(pad.GetNet());b.Add(t)
 pcbnew.ZONE_FILLER(b).Fill(b.Zones());pcbnew.SaveBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb',b)
 print('SAVED via',cx,cy,'from',px0,py0,'segs',len(pts)-1)
