import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
for fp in b.GetFootprints():
 for p in fp.Pads():
  if p.GetNetname()=='3V3_SENSOR':
   q=p.GetPosition();x,y=mm(q.x),mm(q.y)
   if x<20 and y<35: print('PAD',fp.GetReference()+'.'+p.GetNumber(),round(x,2),round(y,2))
for t in b.GetTracks():
 if t.GetNetname()!='3V3_SENSOR': continue
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition();x,y=mm(q.x),mm(q.y)
  if x<20 and y<35: print('VIA',round(x,2),round(y,2))
 else:
  s=t.GetStart();e=t.GetEnd();x1,y1,x2,y2=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
  if min(x1,x2)<20 and min(y1,y2)<35 and max(y1,y2)>0:
   print(t.GetLayerName(),f'{x1:.2f},{y1:.2f}->{x2:.2f},{y2:.2f}',round(mm(t.GetLength()),1))
