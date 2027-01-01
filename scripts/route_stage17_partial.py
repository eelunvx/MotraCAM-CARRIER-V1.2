import pcbnew, os, numpy as np, heapq, math
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
F=pcbnew.F_Cu; B=pcbnew.B_Cu; N=1601; SENT=-1000; S=20
ownerF=np.zeros((N,N),np.int32); ownerB=np.zeros((N,N),np.int32); bvia=np.zeros((N,N),bool); hardF=np.zeros((N,N),np.int32); hardB=np.zeros((N,N),np.int32); viaMask=np.zeros((N,N),bool)
def rect(arr,x0,y0,x1,y1,val):
 a=max(0,int(math.floor(x0*S))); c=min(N-1,int(math.ceil(x1*S))); e=max(0,int(math.floor(y0*S))); f=min(N-1,int(math.ceil(y1*S)))
 if a<=c and e<=f: arr[e:f+1,a:c+1]=val
def rectk(arr,x0,y0,x1,y1,val):
 a=max(0,int(math.floor(x0*S))); c=min(N-1,int(math.ceil(x1*S))); e=max(0,int(math.floor(y0*S))); f=min(N-1,int(math.ceil(y1*S)))
 if a<=c and e<=f:
  sub=arr[e:f+1,a:c+1]; sub[(sub==0)|(sub==val)]=val
def disk(arr,x,y,r,val):
 a=max(0,int(math.floor((x-r)*S))); c=min(N-1,int(math.ceil((x+r)*S))); e=max(0,int(math.floor((y-r)*S))); f=min(N-1,int(math.ceil((y+r)*S)))
 if a>c or e>f: return
 yy,xx=np.ogrid[e:f+1,a:c+1]; m=(xx/float(S)-x)**2+(yy/float(S)-y)**2<=r*r+1e-9; arr[e:f+1,a:c+1][m]=val
def diskk(arr,x,y,r,val):
 a=max(0,int(math.floor((x-r)*S))); c=min(N-1,int(math.ceil((x+r)*S))); e=max(0,int(math.floor((y-r)*S))); f=min(N-1,int(math.ceil((y+r)*S)))
 if a>c or e>f: return
 yy,xx=np.ogrid[e:f+1,a:c+1]; m=(xx/float(S)-x)**2+(yy/float(S)-y)**2<=r*r+1e-9
 sub=arr[e:f+1,a:c+1]; mm=m&((sub==0)|(sub==val)); sub[mm]=val
def dilate(mask,r):
 out=np.zeros_like(mask)
 rr=int(r)
 for dy in range(-rr,rr+1):
  for dx in range(-rr,rr+1):
   if dx*dx+dy*dy>rr*rr: continue
   ys0=max(0,dy); ys1=min(N,N+dy); xs0=max(0,dx); xs1=min(N,N+dx)
   out[ys0:ys1,xs0:xs1] |= mask[ys0-dy:ys1-dy,xs0-dx:xs1-dx]
 return out
def mark_pad(p):
 bb=p.GetBoundingBox(); x0=pcbnew.ToMM(bb.GetX()); y0=pcbnew.ToMM(bb.GetY()); x1=x0+pcbnew.ToMM(bb.GetWidth()); y1=y0+pcbnew.ToMM(bb.GetHeight())
 nc=p.GetNetCode() if p.GetNetCode()>0 else SENT
 pth=p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH,pcbnew.PAD_ATTRIB_NPTH)
 if pth or p.IsOnLayer(F): rectk(ownerF,x0,y0,x1,y1,nc); rect(hardF,x0,y0,x1,y1,nc)
 if pth or p.IsOnLayer(B): rectk(ownerB,x0,y0,x1,y1,nc); rect(hardB,x0,y0,x1,y1,nc)
 rect(bvia,x0-0.45,y0-0.45,x1+0.45,y1+0.45,1)
def mark_track(t):
 bb=t.GetBoundingBox(); x0=pcbnew.ToMM(bb.GetX()); y0=pcbnew.ToMM(bb.GetY()); x1=x0+pcbnew.ToMM(bb.GetWidth()); y1=y0+pcbnew.ToMM(bb.GetHeight())
 nc=t.GetNetCode() if t.GetNetCode()>0 else SENT
 if isinstance(t,pcbnew.PCB_VIA):
  x=pcbnew.ToMM(t.GetPosition().x); y=pcbnew.ToMM(t.GetPosition().y); diskk(ownerF,x,y,0.6,nc); diskk(ownerB,x,y,0.6,nc); disk(hardF,x,y,0.3,nc); disk(hardB,x,y,0.3,nc); disk(viaMask,x,y,0.01,1); disk(bvia,x,y,0.8,1)
 else:
  w=pcbnew.ToMM(t.GetWidth()); arr=ownerF if t.GetLayer()==F else ownerB; e=w/2
  rectk(arr,x0-e,y0-e,x1+e,y1+e,nc); ev=w/2+0.45; rect(bvia,x0-ev,y0-ev,x1+ev,y1+ev,1); harr=hardF if t.GetLayer()==F else hardB; rect(harr,x0,y0,x1,y1,nc)
for fp in b.GetFootprints():
 for p in fp.Pads(): mark_pad(p)
 try: zs=list(fp.Zones())
 except: zs=[]
 for z in zs:
  if z.GetIsRuleArea():
   bb=z.GetBoundingBox(); x0=pcbnew.ToMM(bb.GetX())-0.25; y0=pcbnew.ToMM(bb.GetY())-0.25; x1=x0+pcbnew.ToMM(bb.GetWidth())+0.5; y1=y0+pcbnew.ToMM(bb.GetHeight())+0.5
   if z.IsOnLayer(F): rectk(ownerF,x0,y0,x1,y1,SENT); rect(hardF,x0,y0,x1,y1,SENT)
   if z.IsOnLayer(B): rectk(ownerB,x0,y0,x1,y1,SENT); rect(hardB,x0,y0,x1,y1,SENT)
   rect(bvia,x0-0.2,y0-0.2,x1+0.2,y1+0.2,1)
for t in b.GetTracks(): mark_track(t)
for i in range(N):
 for j in range(N):
  if i<12 or j<12 or i>N-14 or j>N-14: ownerF[j,i]=-1; ownerB[j,i]=-1; hardF[j,i]=-1; hardB[j,i]=-1
  if i<8 or j<8 or i>N-9 or j>N-9: bvia[j,i]=1
POWER={'GND','PORT_VCC_RAW','PORT_VCC_FUSED','20V_PROTECTED','SW_BUCK','BOOT','5V_BUCK','5V_CM0','3V3_MCU','3V3_SENSOR','CM0_3V3','CM0_1V8','USB_VBUS','20V_IR','ILM_5V','VCC_5V','VCC_3V3','CHASSIS_GND','LED_A'}
existing=set(t.GetNetname() for t in b.GetTracks())
pads={}
for fp in b.GetFootprints():
 for p in fp.Pads():
  n=p.GetNetname()
  if not n or n in POWER: continue
  bb=p.GetBoundingBox(); pos=p.GetPosition(); pth=p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH,pcbnew.PAD_ATTRIB_NPTH)
  pads.setdefault(n,[]).append((fp.GetReference()+'.'+p.GetNumber(),pcbnew.ToMM(pos.x),pcbnew.ToMM(pos.y),(pcbnew.ToMM(bb.GetX()),pcbnew.ToMM(bb.GetY()),pcbnew.ToMM(bb.GetX()+bb.GetWidth()),pcbnew.ToMM(bb.GetY()+bb.GetHeight())),pth))
pads={k:v for k,v in pads.items() if len(v)>=2}
only=os.environ.get('ONLY','').split(',') if os.environ.get('ONLY') else None
if only: pads={k:v for k,v in pads.items() if k in only}
print('FINE nets to route',len(pads),'pairs',sum(len(v)-1 for v in pads.values()),flush=True)
def cells_for_pad(z,nc,allowF,allowB):
 ref,x,y,(x0,y0,x1,y1),pth=z; out=[]
 a=max(12,int(math.floor(x0*S-1e-6))); c=min(N-13,int(math.floor(x1*S+1e-6))); e=max(12,int(math.floor(y0*S-1e-6))); f=min(N-13,int(math.floor(y1*S+1e-6)))
 for gy in range(e,f+1):
  for gx in range(a,c+1):
   if allowF[gy,gx]: out.append((0,gy,gx))
   if pth and allowB[gy,gx]: out.append((1,gy,gx))
 if not out:
  # fallback nearest interior own copper cell
  cc=[]
  for gy in range(e,f+1):
   for gx in range(a,c+1):
    if hardF[gy,gx]==nc: cc.append((0,gy,gx))
    if pth and hardB[gy,gx]==nc: cc.append((1,gy,gx))
  out=cc or [(0,min(N-1,max(0,int(round(y*S)))),min(N-1,max(0,int(round(x*S)))))]
 return out
def astar(nc,srcs,tgts,allowF,allowB,allowVia):
 tF=np.zeros((N,N),bool); tB=np.zeros((N,N),bool)
 for L,y,x in tgts: (tF if L==0 else tB)[y,x]=1
 tx=sum(x for L,y,x in tgts)/len(tgts); ty=sum(y for L,y,x in tgts)/len(tgts)
 INF=1<<30; dist={}; prev={}; h=[]; cnt=0; seeded=0
 for L,y,x in srcs:
  if (L==0 and allowF[y,x]) or (L==1 and allowB[y,x]): seeded+=1
  if L==0 and not allowF[y,x]: continue
  if L==1 and not allowB[y,x]: continue
  s=(L,y,x); dist[s]=0; prev[s]=None; hh=12*(abs(x-tx)+abs(y-ty)); cnt+=1; heapq.heappush(h,(hh,hh,0,cnt,s))
 found=None
 expanded=0
 while h:
  expanded+=1
  if expanded>2000000: return None
  f,hv,d,cc,s=heapq.heappop(h)
  if d!=dist.get(s): continue
  L,y,x=s; tm=tF if L==0 else tB
  if tm[y,x] and ((allowF if L==0 else allowB)[y,x]): found=s; break
  allow=allowF if L==0 else allowB
  for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)):
   ny,nx=y+dy,x+dx
   if ny<12 or nx<12 or ny>N-13 or nx>N-13 or not allow[ny,nx]: continue
   nd=d+10; ns=(L,ny,nx)
   if nd<dist.get(ns,INF):
    dist[ns]=nd; prev[ns]=s; hh=12*(abs(nx-tx)+abs(ny-ty)); cnt+=1; heapq.heappush(h,(nd+hh,hh,nd,cnt,ns))
  if allowVia[y,x]:
   L2=1-L
   if (allowF if L2==0 else allowB)[y,x]:
    ns=(L2,y,x); nd=d+40
    if nd<dist.get(ns,INF):
     dist[ns]=nd; prev[ns]=s; hh=12*(abs(x-tx)+abs(y-ty)); cnt+=1; heapq.heappush(h,(nd+hh,hh,nd,cnt,ns))
 if found is None: return None
 p=[]; s=found
 while s is not None: p.append(s); s=prev[s]
 p.reverse(); return p
def compress(pts):
 out=[pts[0]]; prev=pts[0]; dirv=None
 for p in pts[1:]:
  d=(p[0]-prev[0],p[1]-prev[1])
  if d==(0,0): continue
  if dirv is not None and d[0]*dirv[1]==d[1]*dirv[0] and d[0]*dirv[0]>=0 and d[1]*dirv[1]>=0: out[-1]=p
  else: out.append(p); dirv=d
  prev=p
 return out
def add_obj(n,L,a,c):
 if abs(a[0]-c[0])<1e-6 and abs(a[1]-c[1])<1e-6: return
 t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[0]),pcbnew.FromMM(a[1]))); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(c[0]),pcbnew.FromMM(c[1]))); t.SetWidth(pcbnew.FromMM(0.15)); t.SetLayer(F if L==0 else B); t.SetNet(n); b.Add(t)
 arr=ownerF if L==0 else ownerB; e=0.15/2; rectk(arr,min(a[0],c[0])-e,min(a[1],c[1])-e,max(a[0],c[0])+e,max(a[1],c[1])+e,n.GetNetCode()); ev=0.15/2+0.45; rect(bvia,min(a[0],c[0])-ev,min(a[1],c[1])-ev,max(a[0],c[0])+ev,max(a[1],c[1])+ev,1); harr=hardF if L==0 else hardB; rect(harr,min(a[0],c[0])-0.1,min(a[1],c[1])-0.1,max(a[0],c[0])+0.1,max(a[1],c[1])+0.1,n.GetNetCode())
def add_via(n,x,y):
 v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))); v.SetWidth(pcbnew.FromMM(0.6)); v.SetDrill(pcbnew.FromMM(0.3)); v.SetLayerPair(F,B); v.SetNet(n); b.Add(v)
 diskk(ownerF,x,y,0.6,n.GetNetCode()); diskk(ownerB,x,y,0.6,n.GetNetCode()); disk(hardF,x,y,0.3,n.GetNetCode()); disk(hardB,x,y,0.3,n.GetNetCode()); disk(viaMask,x,y,0.01,1); disk(bvia,x,y,0.8,1)
def commit2(name,nc,path,p_start,p_end):
 n=b.FindNet(name)
 segs=[]; cur=None
 for L,gy,gx in path:
  if cur is None or cur[0]!=L:
   if cur: segs.append(cur)
   cur=[L,[(gy,gx)]]
  else: cur[1].append((gy,gx))
 if cur: segs.append(cur)
 for si,(L,pts) in enumerate(segs):
  xy=[(gx/float(S),gy/float(S)) for gy,gx in pts]
  if si==0:
   if tuple(round(v,2) for v in xy[0])!=tuple(round(v,2) for v in (p_start[1],p_start[2])): xy=[(p_start[1],p_start[2])]+xy
  if si==len(segs)-1:
   if tuple(round(v,2) for v in xy[-1])!=tuple(round(v,2) for v in (p_end[1],p_end[2])): xy=xy+[(p_end[1],p_end[2])]
  cc=compress(xy)
  for a,c in zip(cc,cc[1:]): add_obj(n,L,a,c)
 for s1,s2 in zip(segs,segs[1:]):
  gy,gx=s1[1][-1]; add_via(n,gx/float(S),gy/float(S))
fails=[]; done=0
def prio(item):
 n,v=item; hi=0 if n.startswith(('USB_','CSI_','CAM_')) else 1
 xs=[z[1] for z in v]; ys=[z[2] for z in v]
 return (hi,(max(xs)-min(xs))+(max(ys)-min(ys)))
PAIR=os.environ.get('PAIR','')
for name,plist in sorted(pads.items(),key=prio):
 if PAIR:
  pn,pr1,pr2=PAIR.split(':')
  if name!=pn: continue
  plist=[next(z for z in plist if z[0]==pr1),next(z for z in plist if z[0]==pr2)]
 nc=b.FindNet(name).GetNetCode()
 order=[plist[0]]; rest=plist[1:]
 while rest:
  cx,cy=order[-1][1],order[-1][2]; rest.sort(key=lambda z:(z[1]-cx)**2+(z[2]-cy)**2); order.append(rest.pop(0))
 pairdone=0; failed=None
 for p1,p2 in zip(order,order[1:]):
  badF=(hardF!=0)&(hardF!=nc); badB=(hardB!=0)&(hardB!=nc)
  allowF=~dilate(badF,6); allowB=~dilate(badB,6)
  badU=badF|badB
  allowVia=~(dilate(badU,10)|dilate(viaMask,16)|(hardF==-1)|(hardB==-1))
  srcs=cells_for_pad(p1,nc,allowF,allowB); tgts=cells_for_pad(p2,nc,allowF,allowB)
  path=astar(nc,srcs,tgts,allowF,allowB,allowVia)
  if path is None:
   print('  DBG',name,p1[0],p1[1:3],'src',len(srcs),srcs[:2],'tgt',len(tgts),tgts[:2],flush=True); failed=(p1[0],p2[0]); break
  commit2(name,nc,path,p1,p2); pairdone+=1
 if pairdone:
  b.Save('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
  print('OK',name,'pairs',pairdone,'of',len(order)-1,('fail '+str(failed) if failed else ''),flush=True)
 else:
  fails.append((name,failed[0],failed[1])); print('FAIL',name,failed,flush=True)
print('DONE',done,'FAIL',fails)
b.Save('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')