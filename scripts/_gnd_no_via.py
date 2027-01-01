import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); mm=pcbnew.ToMM
pts=[]
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA) and t.GetNetname()=='GND':
  p=t.GetPosition(); pts.append((mm(p.x),mm(p.y),'via'))
for fp in b.GetFootprints():
 for p in fp.Pads():
  if p.GetNetname()=='GND' and p.GetDrillSize().x>0:
   q=p.GetPosition(); pts.append((mm(q.x),mm(q.y),'pad'))
for z in b.Zones():
 if z.GetNetname()!='GND' or z.GetZoneName()=='GND_plane': continue
 ps=z.GetFilledPolysList(z.GetLayer()); print('ZONE',z.GetZoneName())
 for i in range(ps.OutlineCount()):
  ch=ps.Outline(i)
  p2=[(mm(ch.CPoint(k).x),mm(ch.CPoint(k).y)) for k in range(ch.PointCount())]
  xs=[q[0] for q in p2]; ys=[q[1] for q in p2]; area=0
  for (x1,y1),(x2,y2) in zip(p2,p2[1:]+p2[:1]): area+=x1*y2-x2*y1
  area=abs(area)/2
  # point in polygon test simple ray cast
  def inside(x,y):
   ins=False; n=len(p2)
   for i2 in range(n):
    x1,y1=p2[i2]; x2,y2=p2[(i2+1)%n]
    if ((y1>y)!=(y2>y)) and x < (x2-x1)*(y-y1)/(y2-y1)+x1: ins=not ins
   return ins
  hits=[k for k in pts if inside(k[0],k[1])]
  if not hits and area>0.2:
   print(' NOVIA isl',i,'area%.2f'%area,'bbox %.1f,%.1f - %.1f,%.1f'%(min(xs),min(ys),max(xs),max(ys)),'cen %.1f,%.1f'%(sum(xs)/len(xs),sum(ys)/len(ys)))
