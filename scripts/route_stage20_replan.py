import pcbnew, os, numpy as np, heapq, math, time
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
F=pcbnew.F_Cu; B=pcbnew.B_Cu; N=1601; SENT=-1000; S=20
ownerF=np.zeros((N,N),np.int32); ownerB=np.zeros((N,N),np.int32)
hardF=np.zeros((N,N),np.int32); hardB=np.zeros((N,N),np.int32)
viaMask=np.zeros((N,N),bool); viaPad=np.zeros((N,N),bool); hvoltF=np.zeros((N,N),bool); hvoltB=np.zeros((N,N),bool)
HV={'20V_IR','20V_PROTECTED','PORT_VCC_RAW','PORT_VCC_FUSED'}
def rect(arr,x0,y0,x1,y1,val):
 a=max(0,int(math.floor(x0*S+1e-6))); c=min(N-1,int(math.ceil(x1*S-1e-6))); e=max(0,int(math.floor(y0*S+1e-6))); f=min(N-1,int(math.ceil(y1*S-1e-6)))
 if a<=c and e<=f: arr[e:f+1,a:c+1]=val
def rectk(arr,x0,y0,x1,y1,val):
 a=max(0,int(math.floor(x0*S+1e-6))); c=min(N-1,int(math.ceil(x1*S-1e-6))); e=max(0,int(math.floor(y0*S+1e-6))); f=min(N-1,int(math.ceil(y1*S-1e-6)))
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
 out=np.zeros_like(mask); rr=int(r)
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
 if p.GetNetname() in HV:
  rect(hvoltF,x0,y0,x1,y1,1); rect(hvoltB,x0,y0,x1,y1,1)
 rect(viaPad,x0-0.35,y0-0.35,x1+0.35,y1+0.35,1)
def mark_track(t):
 bb=t.GetBoundingBox(); x0=pcbnew.ToMM(bb.GetX()); y0=pcbnew.ToMM(bb.GetY()); x1=x0+pcbnew.ToMM(bb.GetWidth()); y1=y0+pcbnew.ToMM(bb.GetHeight())
 nc=t.GetNetCode() if t.GetNetCode()>0 else SENT
 if isinstance(t,pcbnew.PCB_VIA):
  x=pcbnew.ToMM(t.GetPosition().x); y=pcbnew.ToMM(t.GetPosition().y)
  diskk(ownerF,x,y,0.6,nc); diskk(ownerB,x,y,0.6,nc); disk(hardF,x,y,0.3,nc); disk(hardB,x,y,0.3,nc)
  disk(viaMask,x,y,0.01,1); disk(viaPad,x,y,0.35,1)
 else:
  w=pcbnew.ToMM(t.GetWidth()); arr=ownerF if t.GetLayer()==F else ownerB; e=w/2
  rectk(arr,x0-e,y0-e,x1+e,y1+e,nc); harr=hardF if t.GetLayer()==F else hardB; rect(harr,x0,y0,x1,y1,nc)
  if t.GetNetname() in HV: rect(hvoltF if t.GetLayer()==F else hvoltB,x0,y0,x1,y1,1)
for fp in b.GetFootprints():
 for p in fp.Pads(): mark_pad(p)
 for z in list(fp.Zones()):
  if z.GetIsRuleArea():
   bb=z.GetBoundingBox(); x0=pcbnew.ToMM(bb.GetX())-0.25; y0=pcbnew.ToMM(bb.GetY())-0.25; x1=x0+pcbnew.ToMM(bb.GetWidth())+0.5; y1=y0+pcbnew.ToMM(bb.GetHeight())+0.5
   if z.IsOnLayer(F): rectk(ownerF,x0,y0,x1,y1,SENT); rect(hardF,x0,y0,x1,y1,SENT)
   if z.IsOnLayer(B): rectk(ownerB,x0,y0,x1,y1,SENT); rect(hardB,x0,y0,x1,y1,SENT)
  
for t in b.GetTracks(): mark_track(t)
ko=os.environ.get('KEEPOUT','')
if ko:
 for bxs in ko.split(';'):
  kx0,ky0,kx1,ky1=[float(v) for v in bxs.split(',')]
  rect(hardF,kx0,ky0,kx1,ky1,SENT); rect(hardB,kx0,ky0,kx1,ky1,SENT)
  print('KEEP OUT',kx0,ky0,kx1,ky1,flush=True)
for i in range(N):
 for j in range(N):
  if i<12 or j<12 or i>N-14 or j>N-14: ownerF[j,i]=-1; ownerB[j,i]=-1; hardF[j,i]=-1; hardB[j,i]=-1
  if i<12 or j<12 or i>N-13 or j>N-13: viaPad[j,i]=1
PROTECT_PREFIX=('USB_','CSI_','CAM_RX_','CAM_TX_')
PROTECT={'LED_A','SHDN_3V3','IGND','SW_BUCK','BOOT','5V_BUCK','20V_PROTECTED','PORT_VCC_FUSED',
         'GND','3V3_MCU','3V3_SENSOR','5V_CM0','CHASSIS_GND','CM0_3V3','CM0_1V8','20V_IR','PORT_VCC_RAW','USB_VBUS',
         'VCC_5V','VCC_3V3'}
def protected(n): return n in PROTECT or any(n.startswith(p) for p in PROTECT_PREFIX)
CRIT=['FSIN_SENSOR','NRST_MCU','SHUTTER_SENSOR','I2C_SCL_CM0','I2C_SDA_CM0','EN_DBG','IR_STROBE','CAM_GPIO','COMP_BUCK','SWDIO','ILM_5V','CM0_nRPIBOOT']
pads={}
for fp in b.GetFootprints():
 for p in fp.Pads():
  n=p.GetNetname()
  if not n or protected(n): continue
  bb=p.GetBoundingBox(); pos=p.GetPosition(); pth=p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH,pcbnew.PAD_ATTRIB_NPTH)
  pads.setdefault(n,[]).append((fp.GetReference()+'.'+p.GetNumber(),pcbnew.ToMM(pos.x),pcbnew.ToMM(pos.y),(pcbnew.ToMM(bb.GetX()),pcbnew.ToMM(bb.GetY()),pcbnew.ToMM(bb.GetX()+bb.GetWidth()),pcbnew.ToMM(bb.GetY()+bb.GetHeight())),pth))
pads={k:v for k,v in pads.items() if len(v)>=2}
print('nets to route',len(pads),sorted(pads.keys()),flush=True)
def cells_for_pad(z,allowF,allowB):
 ref,x,y,(x0,y0,x1,y1),pth=z; out=[]
 a=max(12,int(math.floor(x0*S-1e-6))); c=min(N-13,int(math.floor(x1*S+1e-6))); e=max(12,int(math.floor(y0*S-1e-6))); f=min(N-13,int(math.floor(y1*S+1e-6)))
 for gy in range(e,f+1):
  for gx in range(a,c+1):
   if allowF[gy,gx]: out.append((0,gy,gx))
   if pth and allowB[gy,gx]: out.append((1,gy,gx))
 if not out:
  out=[(0,min(N-1,max(0,int(round(y*S)))),min(N-1,max(0,int(round(x*S)))))]
 return out
def astar(nc,srcs,tgts,allowF,allowB,allowVia):
 tF=np.zeros((N,N),bool); tB=np.zeros((N,N),bool); tfl=F; tbl=B
 for L,y,x in tgts: (tF if L==0 else tB)[y,x]=1
 tx=sum(x for L,y,x in tgts)/len(tgts); ty=sum(y for L,y,x in tgts)/len(tgts)
 INF=1<<30; dist={}; prev={}; h=[]; cnt=0
 for L,y,x in srcs:
  if (L==0 and not allowF[y,x]) or (L==1 and not allowB[y,x]): continue
  s=(L,y,x); dist[s]=0; prev[s]=None; hh=12*(abs(x-tx)+abs(y-ty)); cnt+=1; heapq.heappush(h,(hh,hh,0,cnt,s))
 found=None; expanded=0
 while h:
  expanded+=1
  if expanded>5000000: return None,expanded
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
 if found is None: return None,expanded
 p=[]; s=found
 while s is not None: p.append(s); s=prev[s]
 p.reverse(); return p,expanded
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
 arr=ownerF if L==0 else ownerB; e=0.15/2
 rectk(arr,min(a[0],c[0])-e,min(a[1],c[1])-e,max(a[0],c[0])+e,max(a[1],c[1])+e,n.GetNetCode())
 harr=hardF if L==0 else hardB; rect(harr,min(a[0],c[0])-0.1,min(a[1],c[1])-0.1,max(a[0],c[0])+0.1,max(a[1],c[1])+0.1,n.GetNetCode())
def add_via(n,x,y):
 v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))); v.SetWidth(pcbnew.FromMM(0.6)); v.SetDrill(pcbnew.FromMM(0.3)); v.SetLayerPair(F,B); v.SetNet(n); b.Add(v)
 diskk(ownerF,x,y,0.6,n.GetNetCode()); diskk(ownerB,x,y,0.6,n.GetNetCode()); disk(hardF,x,y,0.3,n.GetNetCode()); disk(hardB,x,y,0.3,n.GetNetCode()); disk(viaMask,x,y,0.01,1); disk(viaPad,x,y,0.35,1)
def commit(name,nc,path,p_start,p_end):
 n=b.FindNet(name); segs=[]; cur=None
 for L,gy,gx in path:
  if cur is None or cur[0]!=L:
   if cur: segs.append(cur)
   cur=[L,[(gy,gx)]]
  else: cur[1].append((gy,gx))
 if cur: segs.append(cur)
 for si,(L,pts) in enumerate(segs):
  xy=[(gx/float(S),gy/float(S)) for gy,gx in pts]
  if si==0 and tuple(round(v,2) for v in xy[0])!=tuple(round(v,2) for v in (p_start[1],p_start[2])): xy=[(p_start[1],p_start[2])]+xy
  if si==len(segs)-1 and tuple(round(v,2) for v in xy[-1])!=tuple(round(v,2) for v in (p_end[1],p_end[2])): xy=xy+[(p_end[1],p_end[2])]
  cc=compress(xy)
  for a,c in zip(cc,cc[1:]): add_obj(n,L,a,c)
 for s1,s2 in zip(segs,segs[1:]):
  gy,gx=s1[1][-1]; add_via(n,gx/float(S),gy/float(S))
def span(v):
 xs=[z[1] for z in v]; ys=[z[2] for z in v]; return (max(xs)-min(xs))+(max(ys)-min(ys))
rest=[n for n in pads if n not in CRIT]
rest.sort(key=lambda n:-span(pads[n]))
order_nets=[n for n in CRIT if n in pads]+rest
ONLY=os.environ.get('ONLY','').split(',') if os.environ.get('ONLY') else None
if ONLY: order_nets=[n for n in ONLY if n in pads]; print('ONLY',order_nets,flush=True)
fails=[]; t0=time.time()
for name in order_nets:
 nc=b.FindNet(name).GetNetCode(); plist=pads[name]
 # start at pad nearest centroid
 cx=sum(z[1] for z in plist)/len(plist); cy=sum(z[2] for z in plist)/len(plist)
 plist=sorted(plist,key=lambda z:(z[1]-cx)**2+(z[2]-cy)**2)
 tree=[plist[0]]; todo=plist[1:]; npair=0; failed=None; forced=None
 fp=os.environ.get('FIRSTPAIR','')
 if fp:
  parts=fp.split(':')
  if len(parts)==3 and parts[0]==name:
   r1,r2=parts[1],parts[2]
   a=next(z for z in plist if z[0]==r1); c=next(z for z in plist if z[0]==r2)
   tree=[a]; todo=[z for z in plist if z[0]!=r1]; forced=(r1,r2)
 while todo:
  if forced:
   r1,r2=forced; forced=None
   p1=next(z for z in tree if z[0]==r1); p2=next(z for z in todo if z[0]==r2); j=todo.index(p2)
  else:
   best=None
   for i,a in enumerate(tree):
    for j,c in enumerate(todo):
     d=(a[1]-c[1])**2+(a[2]-c[2])**2
     if best is None or d<best[0]: best=(d,i,j)
   _,i,j=best; p1=tree[i]; p2=todo[j]
  badF=(hardF!=0)&(hardF!=nc); badB=(hardB!=0)&(hardB!=nc)
  allowF=~dilate(badF,6); allowB=~dilate(badB,6)
  allowF &= ~dilate(hvoltF,7); allowB &= ~dilate(hvoltB,7)
  badU=badF|badB
  allowVia=~(dilate(badU,10)|dilate(hvoltF|hvoltB,12)|dilate(viaMask,16)|viaPad|(hardF==-1)|(hardB==-1))
  srcs=cells_for_pad(p1,allowF,allowB); tgts=cells_for_pad(p2,allowF,allowB)
  path,exp=astar(nc,srcs,tgts,allowF,allowB,allowVia)
  if path is None:
   failed=(p1[0],p2[0]); print('  FAILPAIR',name,p1[0],p2[0],'srcN',len(srcs),'tgtN',len(tgts),'src0',srcs[:2],'tgt0',tgts[:2],'exp',exp,'t',round(time.time()-t0,1),flush=True); break
  commit(name,nc,path,p1,p2); tree.append(p2); todo.pop(j); npair+=1
  b.Save('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
 print(('OK ' if not failed else 'PART ')+name,npair,'pairs','t',round(time.time()-t0,1),flush=True)
 if failed: fails.append((name,failed[0],failed[1],npair))
b.Save('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
print('DONE fails',len(fails),fails,flush=True)