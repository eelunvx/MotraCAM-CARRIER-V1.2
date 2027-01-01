import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
rows=[]
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition(); x,y=mm(q.x),mm(q.y)
  if x<10 and 8<y<32: rows.append((round(y,2),round(x,2),'VIA-'+str(round(mm(t.GetWidth())/2,2)),t.GetNetname(),''))
 else:
  s=t.GetStart();e=t.GetEnd();x1,y1,x2,y2=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
  if min(x1,x2)<10 and max(x1,x2)>0 and 8<min(y1,y2)<32 and max(y1,y2)<33:
   rows.append((round(min(y1,y2),2),round(min(x1,x2),2),t.GetLayerName(),t.GetNetname(),f'{x1:.2f},{y1:.2f}->{x2:.2f},{y2:.2f}'))
for r in sorted(rows): print(r)
