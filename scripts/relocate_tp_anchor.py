import pcbnew, math, os, numpy as np
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
F=pcbnew.F_Cu; B=pcbnew.B_Cu; MM=pcbnew.ToMM
S=20; N=1601
SPEC=os.environ['SPEC']  # TP33:28,58:6;TP26:60.45,35.75:5
RAD=float(os.environ.get('SCAN_R','5'))
STEP=0.1
obsf=np.zeros((N,N),bool); obspad=np.zeros((N,N),bool)
def rect(arr,x0,y0,x1,y1):
 a=max(0,int(math.floor(x0*S+1e-6))); c=min(N-1,int(math.ceil(x1*S-1e-6))); e=max(0,int(math.floor(y0*S+1e-6))); f=min(N-1,int(math.ceil(y1*S-1e-6)))
 if a<=c and e<=f: arr[e:f+1,a:c+1]=1
def disk(arr,x,y,r):
 a=max(0,int(math.floor((x-r)*S)));c=min(N-1,int(math.ceil((x+r)*S)));e=max(0,int(math.floor((y-r)*S)));f=min(N-1,int(math.ceil((y+r)*S)))
 if a>c or e>f:return
 yy,xx=np.ogrid[e:f+1,a:c+1];m=(xx/float(S)-x)**2+(yy/float(S)-y)**2<=r*r+1e-9
 arr[e:f+1,a:c+1][m]=1
def seg(arr,x1,y1,x2,y2,r):
 L=math.hypot(x2-x1,y2-y1);n=max(1,int(L*S)+1)
 for i in range(n+1):
  t=i/n;disk(arr,x1+(x2-x1)*t,y1+(y2-y1)*t,r)
# obstacles: all non-target pad/track copper on F.Cu; footprint body bboxes for non-TP footprints (small passives included via pads enough)
for fp in b.GetFootprints():
 ref=fp.GetReference(); is_tp=ref.startswith('TP')
 for p in fp.Pads():
  if p.GetNetname() in ALLNETS if False else False: pass
# build once for all nets: pad mask and F.Cu metal mask (clearance handled separately)
for fp in b.GetFootprints():
 for p in fp.Pads():
  bb=p.GetBoundingBox(); x0=MM(bb.GetX());y0=MM(bb.GetY());x1=x0+MM(bb.GetWidth());y1=y0+MM(bb.GetHeight())
  if p.IsOnLayer(F) or p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH,pcbnew.PAD_ATTRIB_NPTH):
   rect(obspad,x0,y0,x1,y1)
  # body bbox (non-TP footprints) as placement obstacle
 if not fp.GetReference().startswith('TP'):
  bb=fp.GetBoundingBox(False,False); x0=MM(bb.GetX());y0=MM(bb.GetY());x1=x0+MM(bb.GetWidth());y1=y0+MM(bb.GetHeight())
  # only mark PTH body? no, mark bbox as obstacle for pad center
  rect(obstpad_fp := np.zeros((1,1),bool),0,0,0,0) if False else None
  # defer: store bboxes
# store body bboxes list
bodies=[]
for fp in b.GetFootprints():
 if fp.GetReference().startswith('TP'): continue
 bb=fp.GetBoundingBox(False,False); bodies.append((MM(bb.GetX()),MM(bb.GetY()),MM(bb.GetX()+bb.GetWidth()),MM(bb.GetY()+bb.GetHeight())))
tracks=[]
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA):
  x=MM(t.GetPosition().x); y=MM(t.GetPosition().y); tracks.append((x,y,x,y,MM(t.GetWidth(F))/2,t.GetNetname()))
 else:
  if t.GetLayer()!=F: continue
  s=t.GetStart();e=t.GetEnd(); tracks.append((MM(s.x),MM(s.y),MM(e.x),MM(e.y),MM(t.GetWidth())/2,t.GetNetname()))
for item in SPEC.split(';'):
 ref,xy,rad=item.split(':'); ax,ay=[float(v) for v in xy.split(',')]; R=float(rad or RAD)
 fp=b.FindFootprintByReference(ref); pad=fp.FindPadByNumber('1'); net=pad.GetNetname()
 # build masks excluding same-net copper? Actually target net copper is allowed to overlap new track; other-net blocks
 obspad[:]=0; obsF=np.zeros((N,N),bool)
 for f in b.GetFootprints():
  if f.GetReference()==ref: continue
  for p in f.Pads():
   if p.GetNetname()==net: continue
   bb=p.GetBoundingBox();x0=MM(bb.GetX());y0=MM(bb.GetY());x1=x0+MM(bb.GetWidth());y1=y0+MM(bb.GetHeight())
   if p.IsOnLayer(F) or p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH,pcbnew.PAD_ATTRIB_NPTH): rect(obspad,x0,y0,x1,y1)
 for t in b.GetTracks():
  if t.GetNetname()==net: continue
  if isinstance(t,pcbnew.PCB_VIA):
   disk(obsF,MM(t.GetPosition().x),MM(t.GetPosition().y),MM(t.GetWidth(F))/2)
  elif t.GetLayer()==F:
   s=t.GetStart();e=t.GetEnd();seg(obsF,MM(s.x),MM(s.y),MM(e.x),MM(e.y),MM(t.GetWidth())/2)
 # body exclusion: avoid all non-TP body bboxes except maybe anchor component? We need TP outside bodies; anchor at U6 pad inside U6 body means route allowed to go from under body, but TP center must be outside bodies
 bodyok=np.zeros((N,N),bool)
 for (x0,y0,x1,y1) in bodies:
  if not (x0<=ax<=x1 and y0<=ay<=y1): # still all; mark bodies except none
   pass
  rect(bodyok,x0-0.4,y0-0.4,x1+0.4,y1+0.4)
 # pad clear: radius 0.75mm around center must avoid obspad & bodies; use disk check on dilated obs
 obsPadD=obspad.copy()
 # create dilated union via sampling? simpler check candidate using functions
 def pad_free(x,y):
  if x<1.2 or x>78.8 or y<1.2 or y>78.8: return False
  gi=int(round(x*S));gj=int(round(y*S))
  # body bbox test with margin 0.5 (0.5 pad radius + 0.2 clearance -> 0.7)
  for (x0,y0,x1,y1) in bodies:
   if x0-0.75<=x<=x1+0.75 and y0-0.75<=y<=y1+0.75: return False
  # obstacle pads with 0.7 margin: sample circle via rect bbox grid precomputed? use obspad dilated by 14 cells
  if not PADFREE[gj,gi]: return False
  return True
 # precompute dilated masks (square approx of circle; use circle points loops by shifting)
 def dil(mask,r):
  out=np.zeros_like(mask); rr=int(r)
  for dy in range(-rr,rr+1):
   for dx in range(-rr,rr+1):
    if dx*dx+dy*dy>rr*rr: continue
    ys0=max(0,dy);ys1=min(N,N+dy);xs0=max(0,dx);xs1=min(N,N+dx)
    out[ys0:ys1,xs0:xs1]|=mask[ys0-dy:ys1-dy,xs0-dx:xs1-dx]
  return out
 PADFREE=~dil(obspad|obsF,14)
 TRKFREE=~dil(obspad|obsF,7)
 def line_free(x1,y1,x2,y2):
  L=math.hypot(x2-x1,y2-y1);n=max(1,int(L*S)+1)
  for i in range(n+1):
   t=i/n;xx=x1+(x2-x1)*t;yy=y1+(y2-y1)*t
   gi=int(round(xx*S));gj=int(round(yy*S))
   if gi<0 or gi>=N or gj<0 or gj>=N or not TRKFREE[gj,gi]: return False
  return True
 best=None; nscan=int(RAD/STEP) if False else int(R/STEP)
 for ix in range(-nscan,nscan+1):
  for iy in range(-nscan,nscan+1):
   dx=ix*STEP;dy=iy*STEP;d=math.hypot(dx,dy)
   if d>R: continue
   x=round((ax+dx)*20)/20.0; y=round((ay+dy)*20)/20.0
   if not pad_free(x,y): continue
   paths=[]
   if abs(x-ax)<1e-6 or abs(y-ay)<1e-6: paths=[[(ax,ay)]]
   else: paths=[[(x,ay),(ax,ay)],[(ax,y),(ax,ay)]]
   for path in paths:
    px,py=x,y; ok=True
    for qx,qy in path:
     if not line_free(px,py,qx,qy): ok=False;break
     px,py=qx,qy
    if ok:
     score=d+(0 if len(path)==1 else 0.2)
     if best is None or score<best[0]: best=(score,x,y,path)
 print(ref,net,'anchor',ax,ay,'best',best,flush=True)
 if best is None: continue
 _,x,y,path=best
 pp=pad.GetPosition();fpp=fp.GetPosition();offx=MM(pp.x-fpp.x);offy=MM(pp.y-fpp.y)
 fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x-offx),pcbnew.FromMM(y-offy)))
 nobj=pad.GetNet(); px,py=x,y
 # if direct segment from new pad to anchor not blocked? path is L to anchor; add
 for qx,qy in path:
  if abs(px-qx)>1e-6 or abs(py-qy)>1e-6:
   tr=pcbnew.PCB_TRACK(b);tr.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(px),pcbnew.FromMM(py)));tr.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(qx),pcbnew.FromMM(qy)));tr.SetWidth(pcbnew.FromMM(0.2));tr.SetLayer(F);tr.SetNet(nobj);b.Add(tr)
  px,py=qx,qy
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb',b)
print('saved')
