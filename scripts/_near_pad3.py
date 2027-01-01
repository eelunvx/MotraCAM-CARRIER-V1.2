import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition();x,y=mm(q.x),mm(q.y)
  if x<3.5 and 20<y<26: print('VIA',t.GetNetname(),round(x,2),round(y,2))
 else:
  s=t.GetStart();e=t.GetEnd();x1,y1,x2,y2=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
  if min(x1,x2)<3.2 and max(y1,y2)>21.5 and min(y1,y2)<24.2:
   print(t.GetLayerName(),t.GetNetname(),f'{x1:.2f},{y1:.2f}->{x2:.2f},{y2:.2f}')
