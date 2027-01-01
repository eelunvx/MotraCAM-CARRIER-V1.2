import pcbnew,sys,math
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); mm=pcbnew.ToMM
ref,padnum,rad=sys.argv[1],sys.argv[2],float(sys.argv[3])
netarg=sys.argv[4] if len(sys.argv)>4 else None
fp=b.FindFootprintByReference(ref); pad=[p for p in fp.Pads() if p.GetNumber()==padnum][0]
if not netarg: netarg=pad.GetNetname()
px,py=mm(pad.GetPosition().x),mm(pad.GetPosition().y)
# collect obstacles geometries (excluding target net) on F/B
pads=[]; segs=[]
for f in b.GetFootprints():
 for p in f.Pads():
  if p.GetNetname()==netarg: continue
  bb=p.GetBoundingBox(); x0,y0=mm(bb.GetX()),mm(bb.GetY()); x1,y1=x0+mm(bb.GetWidth()),y0+mm(bb.GetHeight())
  # roundrect/oval approximated bbox conservative
  pads.append((x0,y0,x1,y1,p.GetNetname()))
for t in b.GetTracks():
 if t.GetNetname()==netarg: continue
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition(); segs.append((mm(q.x),mm(q.y),mm(q.x),mm(q.y),mm(t.GetWidth())/2,t.GetNetname(),'V'))
 else:
  s=t.GetStart();e=t.GetEnd(); segs.append((mm(s.x),mm(s.y),mm(e.x),mm(e.y),mm(t.GetWidth())/2,t.GetNetname(),'F' if t.GetLayer()==pcbnew.F_Cu else 'B'))
def d_point_seg(x,y,x1,y1,x2,y2):
 dx=x2-x1;dy=y2-y1;L2=dx*dx+dy*dy
 tt=0 if L2==0 else max(0,min(1,((x-x1)*dx+(y-y1)*dy)/L2))
 return math.hypot(x-(x1+tt*dx),y-(y1+tt*dy))
def clearance(x,y,r=0.3,clear=0.2):
 # board edge
 if x<r+clear+0.3 or y<r+clear+0.3 or x>80-r-clear-0.3 or y>80-r-clear-0.3: return None
 for (x0,y0,x1,y1,n) in pads:
  dx=max(x0-x,0,x-x1); dy=max(y0-y,0,y-y1); d=math.hypot(dx,dy)
  if d < r+clear: return None
 for (x1,y1,x2,y2,rad2,n,lay) in segs:
  if d_point_seg(x,y,x1,y1,x2,y2) < r+rad2+clear: return None
 return True
res=[]
step=0.1
for iy in range(-int(rad/step),int(rad/step)+1):
 for ix in range(-int(rad/step),int(rad/step)+1):
  x=round(px+ix*step,2); y=round(py+iy*step,2)
  d=math.hypot(x-px,y-py)
  if d>rad or d<0.1: continue
  if clearance(x,y):
   res.append((d,x,y))
res.sort()
print(f"{ref}.{padnum} {netarg} center=({px:.2f},{py:.2f}) spots={len(res)}")
for d,x,y in res[:15]: print(f"  d={d:.2f} ({x:.2f},{y:.2f})")
