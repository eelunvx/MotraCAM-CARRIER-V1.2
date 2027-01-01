import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition();x,y=mm(q.x),mm(q.y)
  if 0.5<x<8 and 26<y<31.5: print('VIA',t.GetNetname(),round(x,2),round(y,2),round(mm(t.GetWidth())/2,2))
 else:
  if t.GetLayer()!=pcbnew.B_Cu: continue
  s=t.GetStart();e=t.GetEnd();x1,y1,x2,y2=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
  if min(x1,x2)<8 and max(x1,x2)>0.5 and max(y1,y2)>26 and min(y1,y2)<31.5 and mm(t.GetLength())>0.3:
   print(t.GetNetname(),f'{x1:.2f},{y1:.2f}->{x2:.2f},{y2:.2f}',round(mm(t.GetLength()),1),round(mm(t.GetWidth()),2))
