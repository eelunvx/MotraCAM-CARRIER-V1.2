import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition();x,y=mm(q.x),mm(q.y)
  if 1<x<13 and 24<y<29: print('VIA',t.GetNetname(),round(x,2),round(y,2))
 elif t.GetLayer()==pcbnew.F_Cu:
  s=t.GetStart();e=t.GetEnd();x1,y1,x2,y2=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
  if min(x1,x2)<13 and max(x1,x2)>1 and max(y1,y2)>24 and min(y1,y2)<29 and mm(t.GetLength())>0.2:
   print(t.GetNetname(),f'{x1:.2f},{y1:.2f}->{x2:.2f},{y2:.2f}',round(mm(t.GetLength()),1))
