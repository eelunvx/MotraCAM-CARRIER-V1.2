import pcbnew, numpy as np, heapq, math, time
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
F=pcbnew.F_Cu; B=pcbnew.B_Cu
N=801; G=0.1
def gi(v): return int(round(v*10))
def mm(i): return i/10.0
ownerF=np.zeros((N,N),np.int32); ownerB=np.zeros((N,N),np.int32); bvia=np.zeros((N,N),bool)
def rect(arr,x0,y0,x1,y1,val):
 a=max(0,int(math.floor(x0*10))); c=min(N-1,int(math.ceil(x1*10)))
 e=max(0,int(math.floor(y0*10))); f=min(N-1,int(math.ceil(y1*10)))
 if a<=c and e<=f: arr[e:f+1,a:c+1]=val
def disk(arr,x,y,r,val):
 a=max(0,int(math.floor((x-r)*10))); c=min(N-1,int(math.ceil((x+r)*10)))
 e=max(0,int(math.floor((y-r)*10))); f=min(N-1,int(math.ceil((y+r)*10)))
 if a>c or e>f: return
 yy,xx=np.ogrid[e:f+1,a:c+1]; m=(xx/10.0-x)**2+(yy/10.0-y)**2<=r*r+1e-9
 sub=arr[e:f+1,a:c+1]; sub[m]=val
SENT=-1000
def mark_pad(p,ref):
 bb=p.GetBoundingBox(); x0=pcbnew.ToMM(bb.GetX()); y0=pcbnew.ToMM(bb.GetY()); x1=x0+pcbnew.ToMM(bb.GetWidth()); y1=y0+pcbnew.ToMM(bb.GetHeight())
 net=p.GetNetname(); nc=p.GetNetCode() if p.GetNetCode()>0 else SENT
 if p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH,pcbnew.PAD_ATTRIB_NPTH) or p.IsOnLayer(F):
  rect(ownerF,x0-0.3,y0-0.3,x1+0.3,y1+0.3,nc)
 if p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH,pcbnew.PAD_ATTRIB_NPTH) or p.IsOnLayer(B):
  rect(ownerB,x0-0.3,y0-0.3,x1+0.3,y1+0.3,nc)
 rect(bvia,x0-0.5,y0-0.5,x1+0.5,y1+0.5,1)
def mark_track(t):
 bb=t.GetBoundingBox(); x0=pcbnew.ToMM(bb.GetX()); y0=pcbnew.ToMM(bb.GetY()); x1=x0+pcbnew.ToMM(bb.GetWidth()); y1=y0+pcbnew.ToMM(bb.GetHeight()); nc=t.GetNetCode() if t.GetNetCode()>0 else SENT
 if isinstance(t,pcbnew.PCB_VIA):
  x=pcbnew.ToMM(t.GetPosition().x); y=pcbnew.ToMM(t.GetPosition().y)
  disk(ownerF,x,y,0.3+0.2+0.1,nc); disk(ownerB,x,y,0.3+0.2+0.1,nc); disk(bvia,x,y,0.3+0.3+0.2,1); disk(bvia,x,y,0.3+0.1+0.2,1)
 else:
  w=pcbnew.ToMM(t.GetWidth())
  arr=ownerF if t.GetLayer()==F else ownerB
  e=w/2+0.2+0.1; rect(arr,x0-e,y0-e,x1+e,y1+e,nc)
  ev=w/2+0.3+0.2; rect(bvia,x0-ev,y0-ev,x1+ev,y1+ev,1)
for fp in b.GetFootprints():
 for p in fp.Pads(): mark_pad(p,fp.GetReference())
for t in b.GetTracks(): mark_track(t)
for fp in b.GetFootprints():
 try: zs=list(fp.Zones())
 except: zs=[]
 for z in zs:
  if z.GetIsRuleArea():
   bb=z.GetBoundingBox(); x0=pcbnew.ToMM(bb.GetX())-0.25; y0=pcbnew.ToMM(bb.GetY())-0.25; x1=x0+pcbnew.ToMM(bb.GetWidth())+0.5; y1=y0+pcbnew.ToMM(bb.GetHeight())+0.5
   if z.IsOnLayer(F): rect(ownerF,x0,y0,x1,y1,SENT)
   if z.IsOnLayer(B): rect(ownerB,x0,y0,x1,y1,SENT)
   rect(bvia,x0-0.2,y0-0.2,x1+0.2,y1+0.2,1)
# board edge
for i in range(N):
 for j in range(N):
  if i<6 or j<6 or i>N-7 or j>N-7: ownerF[j,i]=-1; ownerB[j,i]=-1
for i in range(N):
 for j in range(N):
  if i<8 or j<8 or i>N-9 or j>N-9: bvia[j,i]=1
POWER={'GND','PORT_VCC_RAW','PORT_VCC_FUSED','20V_PROTECTED','SW_BUCK','BOOT','5V_BUCK','5V_CM0','3V3_MCU','3V3_SENSOR','CM0_3V3','CM0_1V8','USB_VBUS','20V_IR','ILM_5V','ILM_20V','VCC_5V','VCC_3V3','+5V','+3V3','5V_CM0','CHASSIS_GND','LED_A'}
# already routed nets from existing tracks
existing=set()
for t in b.GetTracks(): existing.add(t.GetNetname())
# collect pads per net
pads={}
for fp in b.GetFootprints():
 for p in fp.Pads():
  n=p.GetNetname()
  if not n or n in POWER or n in existing: continue
  pos=p.GetPosition(); bb=p.GetBoundingBox()
  pads.setdefault(n,[]).append((p,pcbnew.ToMM(pos.x),pcbnew.ToMM(pos.y), (pcbnew.ToMM(bb.GetX()),pcbnew.ToMM(bb.GetY()),pcbnew.ToMM(bb.GetX()+bb.GetWidth()),pcbnew.ToMM(bb.GetY()+bb.GetHeight()))))
pads={k:v for k,v in pads.items() if len(v)>=2}
print('nets to route',len(pads),'pairs total',sum(len(v)-1 for v in pads.values()))
# priority: high speed first
def prio(item):
 n,v=item
 hi=0 if n.startswith(('USB_','CSI_','CAM_','FSIN','SHUTTER','STROBE','UART_CM0','UART_MCU','RS485')) else 1
 # estimate bbox
 xs=[p[1] for p in v]; ys=[p[2] for p in v]
 return (hi, (max(xs)-min(xs))+(max(ys)-min(ys)))
items=sorted(pads.items(),key=prio)
edgeMaskF=(ownerF==-1); edgeMaskB=(ownerB==-1)
def cells_for_pad(padinfo,nc):
 p,x,y,(x0,y0,x1,y1)=padinfo
 a=max(0,int(math.ceil(x0*10-1e-6))); c=min(N-1,int(math.floor(x1*10+1e-6)))
 e=max(0,int(math.ceil(y0*10-1e-6))); f=min(N-1,int(math.floor(y1*10+1e-6)))
 out=[]
 for yy in range(e,f+1):
  for xx in range(a,c+1):
   okF=(ownerF[yy,xx] in (0,nc)) and not edgeMaskF[yy,xx]
   okB=(ownerB[yy,xx] in (0,nc)) and not edgeMaskB[yy,xx]
   if okF: out.append((0,yy,xx))
   if okB: out.append((1,yy,xx))
 if not out:
  # fallback nearest cell to center inside pad-ish
  xx=min(N-1,max(0,gi(x))); yy=min(N-1,max(0,gi(y))); out=[(0,yy,xx)]
 return out
def astar(nc,srcs,tgts):
 tgtmask=np.zeros((2,N,N),np.uint8); tgtmaskF=np.zeros((N,N),bool); tgtmaskB=np.zeros((N,N),bool)
 for L,y,x in tgts:
  (tgtmaskF if L==0 else tgtmaskB)[y,x]=1
 # heuristic to target bbox center
 tx=sum(x for L,y,x in tgts)/len(tgts); ty=sum(y for L,y,x in tgts)/len(tgts)
 INF=1<<30
 dist={}; prev={}; h=[]
 cnt=0
 for L,y,x in srcs:
  if L==0 and ownerF[y,x] not in (0,nc): continue
  if L==1 and ownerB[y,x] not in (0,nc): continue
  s=(L,y,x); dist[s]=0; prev[s]=None; cnt+=1
  hh=10*(abs(x-tx)+abs(y-ty)); heapq.heappush(h,(hh,hh,0,cnt,s))
 found=None
 while h:
  f,hv,d,cc,s=heapq.heappop(h)
  if d!=dist.get(s): continue
  L,y,x=s
  tm=tgtmaskF if L==0 else tgtmaskB
  if tm[y,x] and ((ownerF if L==0 else ownerB)[y,x] in (0,nc)):
   found=s; break
  for dy,dx,wgt in ((0,1,10),(0,-1,10),(1,0,10),(-1,0,10)):
   ny=y+dy; nx=x+dx
   if ny<1 or nx<1 or ny>=N-1 or nx>=N-1: continue
   own=ownerF if L==0 else ownerB
   if own[ny,nx] not in (0,nc): continue
   nd=d+wgt
   ns=(L,ny,nx)
   if nd<dist.get(ns,INF):
    dist[ns]=nd; prev[ns]=s; hh=10*(abs(nx-tx)+abs(ny-ty)); cnt+=1; heapq.heappush(h,(nd+hh,hh,nd,cnt,ns))
  # via
  if not bvia[y,x]:
   L2=1-L; own=ownerB if L2==1 else ownerF
   if own[y,x] in (0,nc):
    ns=(L2,y,x); nd=d+35
    if nd<dist.get(ns,INF):
     dist[ns]=nd; prev[ns]=s; hh=10*(abs(x-tx)+abs(y-ty)); cnt+=1; heapq.heappush(h,(nd+hh,hh,nd,cnt,ns))
 if found is None: return None
 path=[]; s=found
 while s is not None: path.append(s); s=prev[s]
 path.reverse(); return path
def compress(path):
 # split by layer; return list of (layer, pts) with pts grid (x,y) ints; collapse collinear
 segs=[]; cur=None
 for L,y,x in path:
  if cur is None or cur[0]!=L:
   if cur: segs.append(cur)
   cur=[L,[(x,y)]]
  else:
   pts=cur[1]
   if len(pts)>=2 and (pts[-1][0]-pts[-2][0],pts[-1][1]-pts[-2][1])==(x-pts[-1][0],y-pts[-1][1]):
    pts[-1]=(x,y)
   else: pts.append((x,y))
 if cur: segs.append(cur)
 return segs
pending=[]
def add_track_seg(n,layer,x1,y1,x2,y2,width):
 pending.append(('t',n,layer,x1,y1,x2,y2,width)); return
 t=pcbnew.PCB_TRACK(b)
 t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(x1),pcbnew.FromMM(y1))); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(x2),pcbnew.FromMM(y2)))
 t.SetWidth(pcbnew.FromMM(width)); t.SetLayer(F if layer==0 else B); t.SetNet(n); b.Add(t)
 # mark obstacles
 arr=ownerF if layer==0 else ownerB
 e=width/2+0.2+0.1
 rect(arr,min(x1,x2)-e,min(y1,y2)-e,max(x1,x2)+e,max(y1,y2)+e,n.GetNetCode())
 ev=width/2+0.3+0.2
 rect(bvia,min(x1,x2)-ev,min(y1,y2)-ev,max(x1,x2)+ev,max(y1,y2)+ev,1)
def add_via(n,x,y):
 pending.append(('v',n,x,y)); return
 v=pcbnew.PCB_VIA(b)
 v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))); v.SetWidth(pcbnew.FromMM(0.6)); v.SetDrill(pcbnew.FromMM(0.3)); v.SetLayerPair(F,B); v.SetNet(n); b.Add(v)
 disk(ownerF,x,y,0.6,n.GetNetCode()); disk(ownerB,x,y,0.6,n.GetNetCode()); disk(bvia,x,y,0.8,1); disk(bvia,x,y,0.6,1)
fails=[]; done=0
W=0.15 if True else 0.2
for name,plist in items:
 nc=b.FindNet(name).GetNetCode()
 # order pads nearest-neighbor from first
 order=[plist[0]]; rest=plist[1:]
 while rest:
  cx,cy=order[-1][1],order[-1][2]
  rest.sort(key=lambda z:(z[1]-cx)**2+(z[2]-cy)**2)
  order.append(rest.pop(0))
 okall=True
 for k in range(len(order)-1):
  p1=order[k]; p2=order[k+1]
  srcs=cells_for_pad(p1,nc); tgts=cells_for_pad(p2,nc)
  path=astar(nc,srcs,tgts)
  if path is None:
   fails.append((name,(round(p1[1],2),round(p1[2],2)),(round(p2[1],2),round(p2[2],2)))); okall=False; break
  segs=compress(path)
  # build connected polyline including pad centers
  used1=False; used2=False
  for si,(L,pts) in enumerate(segs):
   coords=[]
   for idx,(gx,gy) in enumerate(pts):
    coords.append((mm(gx),mm(gy)))
   # stub from pad centers to endpoints on F only if layer F
   if si==0 and L==0 and not used1:
    coords.insert(0,(p1[1],p1[2])); used1=True
   if si==len(segs)-1 and L==0 and not used2:
    coords.append((p2[1],p2[2])); used2=True
   # dedup consecutive identical
   c2=[coords[0]]
   for c in coords[1:]:
    if abs(c[0]-c2[-1][0])>1e-6 or abs(c[1]-c2[-1][1])>1e-6: c2.append(c)
   for a,c in zip(c2,c2[1:]):
    if abs(a[0]-c[0])>1e-6 or abs(a[1]-c[1])>1e-6:
     add_track_seg(b.FindNet(name),L,a[0],a[1],c[0],c[1],W)
  # add vias at layer transitions
  for s1,s2 in zip(segs,segs[1:]):
   gx,gy=s1[1][-1]; add_via(b.FindNet(name),mm(gx),mm(gy))
 if okall:
  # commit buffered objects and mark obstacles
  for it in pending:
   if it[0]=='t':
    _,n,layer,x1,y1,x2,y2,width=it
    t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(x1),pcbnew.FromMM(y1))); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(x2),pcbnew.FromMM(y2))); t.SetWidth(pcbnew.FromMM(width)); t.SetLayer(F if layer==0 else B); t.SetNet(n); b.Add(t)
    arr=ownerF if layer==0 else ownerB; e=width/2+0.3
    rect(arr,min(x1,x2)-e,min(y1,y2)-e,max(x1,x2)+e,max(y1,y2)+e,n.GetNetCode())
    ev=width/2+0.5
    rect(bvia,min(x1,x2)-ev,min(y1,y2)-ev,max(x1,x2)+ev,max(y1,y2)+ev,1)
   else:
    _,n,x,y=it
    v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))); v.SetWidth(pcbnew.FromMM(0.6)); v.SetDrill(pcbnew.FromMM(0.3)); v.SetLayerPair(F,B); v.SetNet(n); b.Add(v)
    disk(ownerF,x,y,0.6,n.GetNetCode()); disk(ownerB,x,y,0.6,n.GetNetCode()); disk(bvia,x,y,0.8,1)
  pending.clear(); done+=1; b.Save('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
 else:
  pending.clear()
 print(('OK ' if okall else 'FAIL ')+name, 'pairs',len(order)-1, 'fails',len(fails),flush=True)
print('DONE',done,'FAIL',fails)
b.Save('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')