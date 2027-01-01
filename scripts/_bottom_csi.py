import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
for net in ['CSI_D1_N','CSI_D1_P','CSI_D2_N']:
 print('==',net)
 for t in b.GetTracks():
  if t.GetNetname()!=net: continue
  if isinstance(t,pcbnew.PCB_VIA):
   q=t.GetPosition();x,y=mm(q.x),mm(q.y)
   if x<10 and y<34: print(' VIA',round(x,2),round(y,2))
   continue
  if t.GetLayer()!=pcbnew.F_Cu: continue
  s=t.GetStart();e=t.GetEnd();x1,y1,x2,y2=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
  if min(x1,x2)<10 and max(x1,x2)<12 and max(y1,y2)>27:
   print(' ',f'{x1:.2f},{y1:.2f}->{x2:.2f},{y2:.2f}',round(mm(t.GetLength()),2))
