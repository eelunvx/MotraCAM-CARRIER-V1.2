import pcbnew, math, os
import numpy as np
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
F=pcbnew.F_Cu; B=pcbnew.B_Cu; MM=pcbnew.ToMM
S=10; N=801
TPS=os.environ.get('TPS','TP15:SHUTTER_SENSOR,TP25:SWCLK_BOOT0,TP26:NRST_MCU,TP12:I2C_SCL_CM0,TP18:UART_MCU_RX,TP35:UART_MCU_RX').split(',')
R=float(os.environ.get('TP_R','8'))
def rect(arr,x0,y0,x1,y1):
 a=max(0,int(math.floor(x0*S+1e-6))); c=min(N-1,int(math.ceil(x1*S-1e-6))); e=max(0,int(math.floor(y0*S+1e-6))); f=min(N-1,int(math.ceil(y1*S-1e-6)))
 if a<=c and e<=f: arr[e:f+1,a:c+1]=1
def disk(arr,x,y,r):
 a=max(0,int(math.floor((x-r)*S))); c=min(N-1,int(math.ceil((x+r)*S))); e=max(0,int(math.floor((y-r)*S))); f=min(N-1,int(math.ceil((y+r)*S)))
 if a>c or e>f: return
 yy,xx=np.ogrid[e:f+1,a:c+1]; m=(xx/float(S)-x)**2+(yy/float(S)-y)**2<=r*r+1e-9
 arr[e:f+1,a:c+1][m]=1
def dilate(mask,rr):
 out=np.zeros_like(mask)
 for dy in range(-rr,rr+1):
  for dx in range(-rr,rr+1):
   if dx*dx+dy*dy>rr*rr: continue
   ys0=max(0,dy); ys1=min(N,N+dy); xs0=max(0,dx); xs1=min(N,N+dx)
   out[ys0:ys1,xs0:xs1] |= mask[ys0-dy:ys1-dy,xs0-dx:xs1-dx]
 return out
def build_obstacles(net,moving):
 obs=np.zeros((N,N),bool)
 for fp in b.GetFootprints():
  ref=fp.GetReference()
  if ref in moving: continue
  istp=False
  for p in fp.Pads():
   if p.GetNetname()==net and not istp: continue
   if p.IsOnLayer(F) or p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH,pcbnew.PAD_ATTRIB_NPTH):
    bb=p.GetBoundingBox(); x0=MM(bb.GetX()); y0=MM(bb.GetY()); x1=x0+MM(bb.GetWidth()); y1=y0+MM(bb.GetHeight())
    rect(obs,x0,y0,x1,y1)
  if istp: continue
  bb=fp.GetBoundingBox(False,False); bw=MM(bb.GetWidth()); bh=MM(bb.GetHeight())
  if os.environ.get('ALLOW_SMALL') and bw<=2.5 and bh<=2.5: continue
  x0=MM(bb.GetX())-0.2; y0=MM(bb.GetY())-0.2; x1=x0+bw+0.4; y1=y0+bh+0.4
  rect(obs,x0,y0,x1,y1)
 for t in b.GetTracks():
  if t.GetNetname()==net: continue
  if isinstance(t,pcbnew.PCB_VIA):
   x=MM(t.GetPosition().x); y=MM(t.GetPosition().y); disk(obs,x,y,MM(t.GetWidth(F))/2)
  else:
   if t.GetLayer()!=F: continue
   s=t.GetStart(); e=t.GetEnd(); r=MM(t.GetWidth())/2
   x1,y1=MM(s.x),MM(s.y); x2,y2=MM(e.x),MM(e.y)
   # mark segment via dense points disks
   L=math.hypot(x2-x1,y2-y1); n=max(1,int(L*S)+1)
   for i in range(n+1):
    tt=i/n; disk(obs,x1+(x2-x1)*tt,y1+(y2-y1)*tt,r)
 return obs
def same_net_points(net,exclude_ref):
 pts=[]
 for fp in b.GetFootprints():
  if fp.GetReference()==exclude_ref: continue
  if str(fp.GetFPID().GetLibItemName()).startswith('TestPoint'): continue
  for p in fp.Pads():
   if p.GetNetname()!=net: continue
   pos=p.GetPosition(); pts.append((MM(pos.x),MM(pos.y)))
 for t in b.GetTracks():
  if t.GetNetname()!=net or isinstance(t,pcbnew.PCB_VIA): continue
  if t.GetLayer()!=F: continue
  s=t.GetStart(); e=t.GetEnd(); pts.append((MM(s.x),MM(s.y))); pts.append((MM(e.x),MM(e.y)))
 return list(set((round(x,3),round(y,3)) for x,y in pts))
moved=[]
for item in TPS:
 ref,net=item.split(':'); fp=b.FindFootprintByReference(ref)
 if fp is None: continue
 moving={ref}
 obs=build_obstacles(net,moving)
 # clearance for TP pad radius 0.5 + 0.2 = 0.7 -> dilate 7
 freePad=~dilate(obs,7)
 # clearance for 0.2mm track: 0.1+0.2=0.3 -> dilate 3
 freeTrack=~dilate(obs,3)
 pts=same_net_points(net,ref)
 best=None
 step=0.2; n=int(R/step)
 for tx,ty in pts:
  for ix in range(-n,n+1):
   for iy in range(-n,n+1):
    dx=ix*step; dy=iy*step; d=math.hypot(dx,dy)
    if d<0.8 or d>R: continue
    x=round((tx+dx)*10)/10.0; y=round((ty+dy)*10)/10.0
    if x<1.5 or x>78.5 or y<1.5 or y>78.5: continue
    gi=int(round(x*S)); gj=int(round(y*S))
    if gi<0 or gi>=N or gj<0 or gj>=N or not freePad[gj,gi]: continue
    # build L paths
    paths=[]
    if abs(dx)<1e-6 or abs(dy)<1e-6: paths=[[(tx,ty)]]
    else: paths=[[(x,ty),(tx,ty)],[(tx,y),(tx,ty)]]
    for path in paths:
     px,py=x,y; ok=True
     for qx,qy in path:
      L=math.hypot(qx-px,qy-py); ns=max(1,int(L*S)+1)
      for k in range(ns+1):
       tt=k/ns; xx=px+(qx-px)*tt; yy=py+(qy-py)*tt
       ii=int(round(xx*S)); jj=int(round(yy*S))
       if ii<0 or ii>=N or jj<0 or jj>=N or not freeTrack[jj,ii]: ok=False; break
      if not ok: break
      px,py=qx,qy
     if ok:
      score=d+(0 if len(path)==1 else 0.3)
      if best is None or score<best[0]: best=(score,x,y,path)
 print(ref,net,'pts',len(pts),'best',best,flush=True)
 if not best: continue
 _,x,y,path=best
 pad=fp.FindPadByNumber('1'); fpp=fp.GetPosition(); pp=pad.GetPosition(); offx=MM(pp.x-fpp.x); offy=MM(pp.y-fpp.y)
 fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x-offx),pcbnew.FromMM(y-offy)))
 nobj=pad.GetNet(); px,py=x,y
 for qx,qy in path:
  tr=pcbnew.PCB_TRACK(b); tr.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(px),pcbnew.FromMM(py))); tr.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(qx),pcbnew.FromMM(qy))); tr.SetWidth(pcbnew.FromMM(0.2)); tr.SetLayer(F); tr.SetNet(nobj); b.Add(tr); px,py=qx,qy
 moved.append(ref)
b.Save('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
print('moved',moved,flush=True)
