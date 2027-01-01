import pcbnew,math
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); mm=pcbnew.ToMM
p0=(29.59,75.6); p1=(28.76,74.8)
pads=[];segs=[];vias=[]
for fp in b.GetFootprints():
 for p in fp.Pads():
  if p.GetNetname()=='GND': continue
  bb=p.GetBoundingBox(); pads.append((mm(bb.GetX()),mm(bb.GetY()),mm(bb.GetX()+bb.GetWidth()),mm(bb.GetY()+bb.GetHeight())))
for t in b.GetTracks():
 if t.GetNetname()=='GND': continue
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition(); vias.append((mm(q.x),mm(q.y),mm(t.GetWidth())/2))
 else:
  s=t.GetStart(); e=t.GetEnd(); segs.append((mm(s.x),mm(s.y),mm(e.x),mm(e.y),mm(t.GetWidth())/2))
def sd(px,py,x1,y1,x2,y2):
 dx=x2-x1;dy=y2-y1;L=dx*dx+dy*dy
 if L==0:return math.hypot(px-x1,py-y1)
 t=max(0,min(1,((px-x1)*dx+(py-y1)*dy)/L));return math.hypot(px-(x1+t*dx),py-(y1+t*dy))
def rd(px,py,x0,y0,x1,y1):
 dx=max(x0-px,0,px-x1);dy=max(y0-py,0,py-y1);return math.hypot(dx,dy)
best=(1e9,None)
for k in range(101):
 x=p0[0]+(p1[0]-p0[0])*k/100; y=p0[1]+(p1[1]-p0[1])*k/100; c=1e9
 for x0,y0,x1,y1 in pads:
  if x0-1<=x<=x1+1 and y0-1<=y<=y1+1: c=min(c,rd(x,y,x0,y0,x1,y1)-0.075)
 for x1,y1,x2,y2,r in segs:
  if min(x1,x2)-1<=x<=max(x1,x2)+1 and min(y1,y2)-1<=y<=max(y1,y2)+1: c=min(c,sd(x,y,x1,y1,x2,y2)-r-0.075)
 for vx,vy,r in vias:
  if abs(x-vx)<1.5 and abs(y-vy)<1.5: c=min(c,math.hypot(x-vx,y-vy)-r-0.075)
 if c<best[0]: best=(c,(round(x,3),round(y,3)))
print('straight min clearance',round(best[0],3),best[1])
