import pcbnew,math
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
for t in b.GetTracks():
 if t.GetNetname()!='I2C_SCL_CM0': continue
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition();x,y=mm(q.x),mm(q.y);d=math.hypot(x-3.04,y-22.8)
  if d<25: print('VIA',round(x,2),round(y,2),round(d,1))
 else:
  s=t.GetStart();e=t.GetEnd();x1,y1,x2,y2=mm(s.x),mm(s.y),mm(e.x),mm(e.y);d=min(math.hypot(x1-3.04,y1-22.8),math.hypot(x2-3.04,y2-22.8))
  if d<25: print(t.GetLayerName(),f'{x1:.2f},{y1:.2f}->{x2:.2f},{y2:.2f}',round(mm(t.GetLength()),2),round(d,1))
