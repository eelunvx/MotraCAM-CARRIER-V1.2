import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
for t in b.GetTracks():
 if t.GetNetname()!='CM0_RUN_PG': continue
 if isinstance(t,pcbnew.PCB_VIA): continue
 s=t.GetStart();e=t.GetEnd();x1,y1,x2,y2=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
 if min(x1,x2)<25 and max(x1,x2)>14 and min(y1,y2)<28 and max(y1,y2)>14 and mm(t.GetLength())>0.3:
  print(t.GetLayerName(),f'{x1:.2f},{y1:.2f}->{x2:.2f},{y2:.2f}',round(mm(t.GetLength()),2))
