import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
print('F obstacles y28..31 x0..7')
for t in b.GetTracks():
 if t.GetLayer()!=pcbnew.F_Cu or isinstance(t,pcbnew.PCB_VIA):
  if isinstance(t,pcbnew.PCB_VIA):
   q=t.GetPosition();x,y=mm(q.x),mm(q.y)
   if x<7 and 27.8<y<31.2: print('VIA',t.GetNetname(),round(x,2),round(y,2))
  continue
 s=t.GetStart();e=t.GetEnd();x1,y1,x2,y2=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
 if max(x1,x2)>0 and min(x1,x2)<7 and max(y1,y2)>27.8 and min(y1,y2)<31.2:
  print(t.GetNetname(),f'{x1:.2f},{y1:.2f}->{x2:.2f},{y2:.2f}',round(mm(t.GetWidth()),2))
print('widths 3v3')
for t in b.GetTracks():
 if t.GetNetname()=='3V3_SENSOR' and not isinstance(t,pcbnew.PCB_VIA):
  s=t.GetStart();e=t.GetEnd();x1,y1,x2,y2=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
  if (abs(x1-2.05)<0.1 and abs(x2-2.05)<0.1) or (abs(x1-2.8)<0.2 and abs(x2-2.8)<0.2 and 26<y1<29):
   print(t.GetLayerName(),f'{x1:.2f},{y1:.2f}->{x2:.2f},{y2:.2f}',round(mm(t.GetWidth()),2))
