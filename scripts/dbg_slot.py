import pcbnew, os, numpy as np, heapq, math, time
b=pcbnew.LoadBoard('/work/audit/_stage20_scl.kicad_pcb')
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
nc=b.FindNet('I2C_SDA_CM0').GetNetCode()
badF=(hardF!=0)&(hardF!=nc); allowF=~dilate(badF,6); allowF &= ~dilate(hvoltF,7)
for x in [28,32,34,35,36,38,40,45,50]:
 rows=[]
 for gy in range(1100,1145):
  if allowF[gy,int(round(x*20))]: rows.append(gy/20)
 print('x',x,'free rows 55.0-57.2:',rows[:5],rows[-5:],'n',len(rows))
# check horizontal continuity near y56.45/56.05 between x27 and50: longest free run count
for y in [56.45,56.5,56.05,55.9,56.6,59.45,59.5,60.5]:
 vals=[allowF[int(round(y*20)),gx] for gx in range(540,1040)]
 # longest run
 best=cur=0
 for v in vals: cur=cur+1 if v else 0; best=max(best,cur)
 print('y',y,'free',sum(vals),'longestrun',best,'xfree',[round((540+i)/20,1) for i,v in enumerate(vals) if v][:6])
