import pcbnew
b=pcbnew.LoadBoard('/work/audit/_stage72_final.kicad_pcb'); mm=pcbnew.ToMM
vias=[]
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA) and t.GetNetname()=='GND':
  p=t.GetPosition(); vias.append((mm(p.x),mm(p.y)))
for z in b.Zones():
 if z.GetNetname()!='GND': continue
 print('ZONE',z.GetZoneName(),b.GetLayerName(z.GetLayer()),'layerid',z.GetLayer())
 ps=z.GetFilledPolysList(z.GetLayer())
 print(' outlines',ps.OutlineCount())
 for i in range(ps.OutlineCount()):
  ch=ps.Outline(i)
  pts=[(mm(ch.CPoint(k).x),mm(ch.CPoint(k).y)) for k in range(ch.PointCount())]
  xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
  # area
  area=0
  for (x1,y1),(x2,y2) in zip(pts,pts[1:]+pts[:1]): area+=x1*y2-x2*y1
  area=abs(area)/2
  nv=sum(1 for x,y in vias if min(xs)<=x<=max(xs) and min(ys)<=y<=max(ys))
  print('  isl',i,'area%.2f'%area,'bbox %.1f,%.1f - %.1f,%.1f'%(min(xs),min(ys),max(xs),max(ys)),'gnd_vias_bbox',nv)
