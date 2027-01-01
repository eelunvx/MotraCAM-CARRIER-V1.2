import pcbnew, numpy as np, heapq, math
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
F=pcbnew.F_Cu; B=pcbnew.B_Cu; N=801; SENT=-1000
ownerF=np.zeros((N,N),np.int32); ownerB=np.zeros((N,N),np.int32); bvia=np.zeros((N,N),bool)
def rect(arr,x0,y0,x1,y1,val):
 a=max(0,int(math.floor(x0*10))); c=min(N-1,int(math.ceil(x1*10))); e=max(0,int(math.floor(y0*10))); f=min(N-1,int(math.ceil(y1*10)))
 if a<=c and e<=f: arr[e:f+1,a:c+1]=val
def disk(arr,x,y,r,val):
 a=max(0,int(math.floor((x-r)*10))); c=min(N-1,int(math.ceil((x+r)*10))); e=max(0,int(math.floor((y-r)*10))); f=min(N-1,int(math.ceil((y+r)*10)))
 if a>c or e>f: return
 yy,xx=np.ogrid[e:f+1,a:c+1]; m=(xx/10.0-x)**2+(yy/10.0-y)**2<=r*r+1e-9; arr[e:f+1,a:c+1][m]=val
def rectk(arr,x0,y0,x1,y1,val):
 a=max(0,int(math.floor(x0*10))); c=min(N-1,int(math.ceil(x1*10))); e=max(0,int(math.floor(y0*10))); f=min(N-1,int(math.ceil(y1*10)))
 if a<=c and e<=f:
  sub=arr[e:f+1,a:c+1]; sub[(sub==0)|(sub==val)]=val
def diskk(arr,x,y,r,val):
 a=max(0,int(math.floor((x-r)*10))); c=min(N-1,int(math.ceil((x+r)*10))); e=max(0,int(math.floor((y-r)*10))); f=min(N-1,int(math.ceil((y+r)*10)))
 if a>c or e>f: return
 yy,xx=np.ogrid[e:f+1,a:c+1]; m=(xx/10.0-x)**2+(yy/10.0-y)**2<=r*r+1e-9
 sub=arr[e:f+1,a:c+1]; mm=m&((sub==0)|(sub==val)); sub[mm]=val
def mark_pad(p):
 bb=p.GetBoundingBox(); x0=pcbnew.ToMM(bb.GetX()); y0=pcbnew.ToMM(bb.GetY()); x1=x0+pcbnew.ToMM(bb.GetWidth()); y1=y0+pcbnew.ToMM(bb.GetHeight())
 nc=p.GetNetCode() if p.GetNetCode()>0 else SENT
 pth=p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH,pcbnew.PAD_ATTRIB_NPTH)
 if pth or p.IsOnLayer(F): rectk(ownerF,x0-0.3,y0-0.3,x1+0.3,y1+0.3,nc)
 if pth or p.IsOnLayer(B): rectk(ownerB,x0-0.3,y0-0.3,x1+0.3,y1+0.3,nc)
 rect(bvia,x0-0.5,y0-0.5,x1+0.5,y1+0.5,1)
def mark_track(t):
 bb=t.GetBoundingBox(); x0=pcbnew.ToMM(bb.GetX()); y0=pcbnew.ToMM(bb.GetY()); x1=x0+pcbnew.ToMM(bb.GetWidth()); y1=y0+pcbnew.ToMM(bb.GetHeight())
 nc=t.GetNetCode() if t.GetNetCode()>0 else SENT
 if isinstance(t,pcbnew.PCB_VIA):
  x=pcbnew.ToMM(t.GetPosition().x); y=pcbnew.ToMM(t.GetPosition().y); diskk(ownerF,x,y,0.6,nc); diskk(ownerB,x,y,0.6,nc); disk(bvia,x,y,0.8,1)
 else:
  w=pcbnew.ToMM(t.GetWidth()); arr=ownerF if t.GetLayer()==F else ownerB; e=w/2+0.3
  rect(arr,x0-e,y0-e,x1+e,y1+e,nc); ev=w/2+0.5; rect(bvia,x0-ev,y0-ev,x1+ev,y1+ev,1)
for fp in b.GetFootprints():
 for p in fp.Pads(): mark_pad(p)
 try: zs=list(fp.Zones())
 except: zs=[]
 for z in zs:
  if z.GetIsRuleArea():
   bb=z.GetBoundingBox(); x0=pcbnew.ToMM(bb.GetX())-0.25; y0=pcbnew.ToMM(bb.GetY())-0.25; x1=x0+pcbnew.ToMM(bb.GetWidth())+0.5; y1=y0+pcbnew.ToMM(bb.GetHeight())+0.5
   if z.IsOnLayer(F): rectk(ownerF,x0,y0,x1,y1,SENT)
   if z.IsOnLayer(B): rectk(ownerB,x0,y0,x1,y1,SENT)
   rect(bvia,x0-0.2,y0-0.2,x1+0.2,y1+0.2,1)
for t in b.GetTracks(): mark_track(t)
for i in range(N):
 for j in range(N):
  if i<6 or j<6 or i>N-7 or j>N-7: ownerF[j,i]=-1; ownerB[j,i]=-1
  if i<8 or j<8 or i>N-9 or j>N-9: bvia[j,i]=1
POWER={'GND','PORT_VCC_RAW','PORT_VCC_FUSED','20V_PROTECTED','SW_BUCK','BOOT','5V_BUCK','5V_CM0','3V3_MCU','3V3_SENSOR','CM0_3V3','CM0_1V8','USB_VBUS','20V_IR','ILM_5V','VCC_5V','VCC_3V3','CHASSIS_GND','LED_A'}
existing=set(t.GetNetname() for t in b.GetTracks())
pads={}
for fp in b.GetFootprints():
 for p in fp.Pads():
  n=p.GetNetname()
  if not n or n in POWER or n in existing: continue
  pos=p.GetPosition(); pads.setdefault(n,[]).append((fp.GetReference()+'.'+p.GetNumber(),pcbnew.ToMM(pos.x),pcbnew.ToMM(pos.y),p))
pads={k:[z for z in v if True] for k,v in pads.items() if len(v)>=2}
# avoid nets whose pads have no-net? keep
items=sorted(pads.items(), key=lambda kv:( (max(z[1] for z in kv[1])-min(z[1] for z in kv[1]))+(max(z[2] for z in kv[1])-min(z[2] for z in kv[1])) ))
print('nets',len(items),'pairs',sum(len(v)-1 for v in items),flush=True)
def line_clear_F(nc,x0,y0,x1,y1):
 # test L1: H then V ; L2 V then H ; use ownerF cells allowed 0/nc
 gx0,gy0=int(round(x0*10)),int(round(y0*10)); gx1,gy1=int(round(x1*10)),int(round(y1*10))
 for mode in (0,1):
  ok=True
  if mode==0: pts=[(x,gy0) for x in range(min(gx0,gx1),max(gx0,gx1)+1)]+[(gx1,y) for y in range(min(gy0,gy1),max(gy0,gy1)+1)]
  else: pts=[(gx0,y) for y in range(min(gy0,gy1),max(gy0,gy1)+1)]+[(x,gy1) for x in range(min(gx0,gx1),max(gx0,gx1)+1)]
  for gx,gy in pts:
   if gx<6 or gy<6 or gx>N-7 or gy>N-7 or ownerF[gy,gx] not in (0,nc): ok=False; break
  if ok: return mode
 return -1
from collections import deque
def pick_via(nc,x,y,padbox):
 # BFS on F from any allowed cell in pad bbox to a cell free for via
 x0,y0,x1,y1=padbox
 gx0=max(7,int(math.floor(x0*10))); gx1=min(N-8,int(math.ceil(x1*10))); gy0=max(7,int(math.floor(y0*10))); gy1=min(N-8,int(math.ceil(y1*10)))
 q=deque(); par={}
 for gy in range(gy0,gy1+1):
  for gx in range(gx0,gx1+1):
   if ownerF[gy,gx] in (0,nc):
    st=(gy,gx); par[st]=None; q.append((st,0))
 maxd=55
 while q:
  (gy,gx),d=q.popleft()
  if d>maxd: continue
  if bvia[gy,gx]==0 and ownerB[gy,gx] in (0,nc) and (gy!=0 and gx!=0):
   # reconstruct
   path=[]; cur=(gy,gx)
   while cur is not None: path.append(cur); cur=par[cur]
   path.reverse()
   return d,gx/10.0,gy/10.0,path
  if d==maxd: continue
  for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)):
   nb=(gy+dy,gx+dx)
   if nb[0]<7 or nb[1]<7 or nb[0]>N-8 or nb[1]>N-8: continue
   if nb in par: continue
   if ownerF[nb[0],nb[1]] in (0,nc):
    par[nb]=(gy,gx); q.append((nb,d+1))
 return None
def astar_B(nc,src,tgt):
 sx,sy=src; tx,ty=tgt
 if ownerB[sy,sx] not in (0,nc) or ownerB[ty,tx] not in (0,nc): return None
 dist={ (sy,sx):0}; prev={(sy,sx):None}; hh=10*(abs(sx-tx)+abs(sy-ty)); h=[(hh,hh,0,0,(sy,sx))]; cnt=0; found=None
 while h:
  f,hv,d,cc,s=heapq.heappop(h)
  if d!=dist.get(s): continue
  y,x=s
  if s==(ty,tx): found=s; break
  for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)):
   ny,nx=y+dy,x+dx
   if ny<7 or nx<7 or ny>N-8 or nx>N-8 or ownerB[ny,nx] not in (0,nc): continue
   nd=d+10; ns=(ny,nx)
   if nd<dist.get(ns,1<<30): dist[ns]=nd; prev[ns]=s; cnt+=1; hh=10*(abs(nx-tx)+abs(ny-ty)); heapq.heappush(h,(nd+hh,hh,nd,cnt,ns))
 if found is None: return None
 p=[]; s=found
 while s is not None: p.append(s); s=prev[s]
 p.reverse(); return p
def compress(pts):
 out=[pts[0]]; prev=pts[0]; dirv=None
 for p in pts[1:]:
  d=(p[0]-prev[0],p[1]-prev[1])
  if d==(0,0): continue
  if dirv is not None and d[0]*dirv[1]==d[1]*dirv[0] and d[0]*dirv[0]>=0 and d[1]*dirv[1]>=0:
   out[-1]=p
  else:
   out.append(p); dirv=d
  prev=p
 return out
def commit_net(name,nc,padlist,vias,paths):
 n=b.FindNet(name)
 # vias
 for vx,vy in vias:
  v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(vx),pcbnew.FromMM(vy))); v.SetWidth(pcbnew.FromMM(0.6)); v.SetDrill(pcbnew.FromMM(0.3)); v.SetLayerPair(F,B); v.SetNet(n); b.Add(v)
  diskk(ownerF,vx,vy,0.6,nc); diskk(ownerB,vx,vy,0.6,nc); disk(bvia,vx,vy,0.8,1)
 # F fanout segments
 for (z,mode),(vx,vy) in zip(padlist,vias):
  x,y=z[1],z[2]
  coords=[(x,y),(vx,y),(vx,vy)] if mode==0 else [(x,y),(x,vy),(vx,vy)]
  coords=[coords[0]]+[c for i,c in enumerate(coords[1:]) if abs(c[0]-coords[i][0])>1e-6 or abs(c[1]-coords[i][1])>1e-6]
  for a,c in zip(coords,coords[1:]):
   t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[0]),pcbnew.FromMM(a[1]))); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(c[0]),pcbnew.FromMM(c[1]))); t.SetWidth(pcbnew.FromMM(0.15)); t.SetLayer(F); t.SetNet(n); b.Add(t)
   e=0.15/2+0.3; rectk(ownerF,min(a[0],c[0])-e,min(a[1],c[1])-e,max(a[0],c[0])+e,max(a[1],c[1])+e,nc); ev=0.15/2+0.5; rect(bvia,min(a[0],c[0])-ev,min(a[1],c[1])-ev,max(a[0],c[0])+ev,max(a[1],c[1])+ev,1)
 # B paths
 for pts in paths:
  cc=compress([(gx/10.0,gy/10.0) for gy,gx in pts])
  for a,c in zip(cc,cc[1:]):
   if abs(a[0]-c[0])<1e-6 and abs(a[1]-c[1])<1e-6: continue
   t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[0]),pcbnew.FromMM(a[1]))); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(c[0]),pcbnew.FromMM(c[1]))); t.SetWidth(pcbnew.FromMM(0.15)); t.SetLayer(B); t.SetNet(n); b.Add(t)
   e=0.15/2+0.3; rectk(ownerB,min(a[0],c[0])-e,min(a[1],c[1])-e,max(a[0],c[0])+e,max(a[1],c[1])+e,nc); ev=0.15/2+0.5; rect(bvia,min(a[0],c[0])-ev,min(a[1],c[1])-ev,max(a[0],c[0])+ev,max(a[1],c[1])+ev,1)
def add_track_obj(n,layer,a,c):
 t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[0]),pcbnew.FromMM(a[1]))); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(c[0]),pcbnew.FromMM(c[1]))); t.SetWidth(pcbnew.FromMM(0.15)); t.SetLayer(F if layer==0 else B); t.SetNet(n); b.Add(t)
 arr=ownerF if layer==0 else ownerB; e=0.15/2+0.3; rectk(arr,min(a[0],c[0])-e,min(a[1],c[1])-e,max(a[0],c[0])+e,max(a[1],c[1])+e,n.GetNetCode()); ev=0.15/2+0.5; rect(bvia,min(a[0],c[0])-ev,min(a[1],c[1])-ev,max(a[0],c[0])+ev,max(a[1],c[1])+ev,1)
def commit_net2(name,nc,chosen,paths,plist):
 n=b.FindNet(name)
 for z,vx,vy,fp in chosen:
  v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(vx),pcbnew.FromMM(vy))); v.SetWidth(pcbnew.FromMM(0.6)); v.SetDrill(pcbnew.FromMM(0.3)); v.SetLayerPair(F,B); v.SetNet(n); b.Add(v)
  diskk(ownerF,vx,vy,0.6,nc); diskk(ownerB,vx,vy,0.6,nc); disk(bvia,vx,vy,0.8,1)
 for z,vx,vy,fp in chosen:
  x,y=z[1],z[2]
  pts=[(x,y)]+[(gx/10.0,gy/10.0) for gy,gx in fp]
  cc=compress(pts)
  for a,c in zip(cc,cc[1:]):
   if abs(a[0]-c[0])>1e-6 or abs(a[1]-c[1])>1e-6: add_track_obj(n,0,a,c)
 for pts in paths:
  cc=compress([(gx/10.0,gy/10.0) for gy,gx in pts])
  for a,c in zip(cc,cc[1:]):
   if abs(a[0]-c[0])>1e-6 or abs(a[1]-c[1])>1e-6: add_track_obj(n,1,a,c)
fails=[]; done=0
for name,plist in items:
 nc=b.FindNet(name).GetNetCode(); chosen=[]; ok=True
 # snapshot arrays for rollback on failure
 savF=ownerF.copy(); savB=ownerB.copy(); savV=bvia.copy()
 for z in plist:
  bb=z[3].GetBoundingBox(); pb=(pcbnew.ToMM(bb.GetX()),pcbnew.ToMM(bb.GetY()),pcbnew.ToMM(bb.GetX()+bb.GetWidth()),pcbnew.ToMM(bb.GetY()+bb.GetHeight()))
  pv=pick_via(nc,z[1],z[2],pb)
  if pv is None: fails.append((name,z[0],'no_via')); ok=False; break
  cost,vx,vy,fpath=pv; chosen.append((z,vx,vy,fpath))
  # reserve via area immediately so later pads do not collide
  disk(bvia,vx,vy,0.8,1)
 if not ok:
  ownerF[:]=savF; ownerB[:]=savB; bvia[:]=savV; continue
 vias=[(vx,vy) for z,vx,vy,fp in chosen]
 paths=[]; ok=True
 for i in range(len(vias)-1):
  sx,sy=int(round(vias[i][0]*10)),int(round(vias[i][1]*10)); tx,ty=int(round(vias[i+1][0]*10)),int(round(vias[i+1][1]*10))
  p=astar_B(nc,(sx,sy),(tx,ty))
  if p is None: fails.append((name,'B_path',chosen[i][0][0],chosen[i+1][0][0])); ok=False; break
  paths.append(p)
 if not ok:
  ownerF[:]=savF; ownerB[:]=savB; bvia[:]=savV; continue
 commit_net2(name,nc,chosen,paths,plist)
 done+=1; b.Save('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
 print('OK',name,'pads',len(plist),'vias',len(vias),'Bsegs',[len(compress(p)) for p in paths],flush=True)
print('DONE',done,'FAIL',fails)
b.Save('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
