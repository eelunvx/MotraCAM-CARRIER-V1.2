import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); mm=pcbnew.ToMM
fp=b.FindFootprintByReference('J1'); print('J1',mm(fp.GetPosition().x),mm(fp.GetPosition().y),fp.GetOrientationDegrees(),fp.GetFPIDAsString())
for p in fp.Pads():
 bb=p.GetBoundingBox(); print(' pad',p.GetNumber(),p.GetNetname(),round(mm(p.GetPosition().x),2),round(mm(p.GetPosition().y),2),'bbox',round(mm(bb.GetX()),2),round(mm(bb.GetY()),2),round(mm(bb.GetX()+bb.GetWidth()),2),round(mm(bb.GetY()+bb.GetHeight()),2))
print('Items near x5..16,y10..30:')
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition(); x,y=mm(q.x),mm(q.y)
  if 4<=x<=16 and 9<=y<=31: print(' V',t.GetNetname(),round(x,2),round(y,2))
 else:
  s=t.GetStart(); e=t.GetEnd(); sx,sy,ex,ey=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
  if max(sx,ex)>=4 and min(sx,ex)<=16 and max(sy,ey)>=9 and min(sy,ey)<=31 and ((sx-ex)**2+(sy-ey)**2)**0.5>0.2:
   print(' ','F' if t.GetLayer()==pcbnew.F_Cu else 'B',t.GetNetname(),round(sx,2),round(sy,2),'->',round(ex,2),round(ey,2))
print('Footprints near:')
for f in b.GetFootprints():
 q=f.GetPosition(); x,y=mm(q.x),mm(q.y)
 if 4<=x<=18 and 8<=y<=32 and f.GetReference() not in ('J1',):
  print(' ',f.GetReference(),round(x,2),round(y,2))
