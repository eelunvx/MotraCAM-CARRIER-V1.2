import pcbnew, os, numpy as np, heapq, math, time
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
F=pcbnew.F_Cu; B=pcbnew.B_Cu; N=1601; SENT=-1000; S=20
ownerF=np.zeros((N,N),np.int32); ownerB=np.zeros((N,N),np.int32)
hardF=np.zeros((N,N),np.int32); hardB=np.zeros((N,N),np.int32)
viaMask=np.zeros((N,N),bool); viaPad=np.zeros((N,N),bool); hvoltF=np.zeros((N,N),bool); hvoltB=np.zeros((N,N),bool)
HV={'20V_IR','20V_PROTECTED','PORT_VCC_RAW','PORT_VCC_FUSED'}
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
for i in range(N):
 for j in range(N):
  if i<12 or j<12 or i>N-14 or j>N-14: ownerF[j,i]=-1; ownerB[j,i]=-1; hardF[j,i]=-1; hardB[j,i]=-1
  if i<12 or j<12 or i>N-13 or j>N-13: viaPad[j,i]=1
fp=b.FindFootprintByReference('J1'); p=fp.FindPadByNumber('3'); nc=p.GetNetCode()
print('nc',nc,'net',p.GetNetname())
badF=(hardF!=0)&(hardF!=nc)
allowF=~dilate(badF,6); allowF &= ~dilate(hvoltF,7)
for gy in range(447,456):
 vals=[]
 for gx in range(55,90):
  if allowF[gy,gx]: vals.append(f'{gx/20:.2f}:h{hardF[gy,gx]}')
 print('y',gy/20, vals[:12], '...n',len(vals))
for gx in range(55,90):
 if hardF[450,gx]!=0 and hardF[450,gx]!=nc:
  print('block at x',gx/20,'code',hardF[450,gx], 'ownerF',ownerF[450,gx])
print('inside pad unique hardF',set(hardF[450,60:87]),'ownerF',set(ownerF[450,60:87]),'hvolt',set(hvoltF[450,60:87]))
print('hvolt sum around',hvoltF[448:454,55:90].sum())
print('allowF inside',allowF[450,60:87].sum())
print('allow raw',(~dilate(badF,6))[450,60:87].sum(),'hv',(~dilate(hvoltF,7))[450,60:87].sum())
for gy in range(444,457):
 idx=np.where(badF[gy,54:93])[0]
 if len(idx): print('badrow',gy/20,'codes',sorted(set(hardF[gy,54+idx])), 'x',round((54+idx[0])/20,2),round((54+idx[-1])/20,2))
print('net82',b.FindNet(82).GetNetname() if b.FindNet(82) else 'none')
for fp2 in b.GetFootprints():
 for p2 in fp2.Pads():
  if p2.GetNetCode()==82:
   bb2=p2.GetBoundingBox(); print('pad82',fp2.GetReference(),p2.GetNumber(),round(pcbnew.ToMM(bb2.GetX()),3),round(pcbnew.ToMM(bb2.GetY()),3),round(pcbnew.ToMM(bb2.GetX()+bb2.GetWidth()),3),round(pcbnew.ToMM(bb2.GetY()+bb2.GetHeight()),3),'attr',p2.GetAttribute())
