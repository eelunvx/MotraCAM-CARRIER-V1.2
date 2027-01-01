import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
for net in ['3V3_SENSOR','CM0_RUN_PG']:
 print('\n==',net)
 for t in b.GetTracks():
  if t.GetNetname()!=net: continue
  if isinstance(t,pcbnew.PCB_VIA):
   q=t.GetPosition();x,y=mm(q.x),mm(q.y)
   if x<22 and y<36: print('VIA',round(x,2),round(y,2))
  else:
   s=t.GetStart();e=t.GetEnd();x1,y1,x2,y2=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
   if max(x1,x2)<22 and max(y1,y2)<36: print(t.GetLayerName(),f'{x1:.2f},{y1:.2f}->{x2:.2f},{y2:.2f}',round(mm(t.GetLength()),2))
