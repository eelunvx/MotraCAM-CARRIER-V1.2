import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
for idx in [10,25]:
 z=b.Zones()[idx]; print('ZONE',idx,z.GetNetname(),z.GetZoneName(),'bbox',[round(v,1) for v in (mm(z.GetBoundingBox().GetX()),mm(z.GetBoundingBox().GetY()),mm(z.GetBoundingBox().GetX()+z.GetBoundingBox().GetWidth()),mm(z.GetBoundingBox().GetY()+z.GetBoundingBox().GetHeight()))])
 # print filled polygons outlines
 poly=z.GetFilledPolysList(z.GetLayer())
 print(' outlines',poly.OutlineCount(),'area',poly.Area()/1e12)
 for i in range(poly.OutlineCount()):
  o=poly.Outline(i); xs=[mm(o.CPoint(k).x) for k in range(o.PointCount())]; ys=[mm(o.CPoint(k).y) for k in range(o.PointCount())]
  print('  ',i,'n',o.PointCount(),'bbox',round(min(xs),1),round(min(ys),1),round(max(xs),1),round(max(ys),1))
 # sample grid find points in
 pts=[]
 for y in [x*0.5 for x in range(int(mm(z.GetBoundingBox().GetY())*2),int((mm(z.GetBoundingBox().GetY())+mm(z.GetBoundingBox().GetHeight()))*2)+1)]:
  for x in [q*0.5 for q in range(int(mm(z.GetBoundingBox().GetX())*2),int((mm(z.GetBoundingBox().GetX())+mm(z.GetBoundingBox().GetWidth()))*2)+1)]:
   p=pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
   if z.HitTest(p,True): pts.append((x,y))
 print(' sample in',len(pts),'first',pts[:12],'last',pts[-12:])
