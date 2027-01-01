import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
for fp in b.GetFootprints():
 for p in fp.Pads():
  if p.GetNetname()=='CM0_RUN_PG':
   q=p.GetPosition();print('PAD',fp.GetReference()+'.'+p.GetNumber(),round(mm(q.x),2),round(mm(q.y),2))
for t in b.GetTracks():
 if t.GetNetname()!='CM0_RUN_PG': continue
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition();print('VIA',round(mm(q.x),2),round(mm(q.y),2))
 else:
  s=t.GetStart();e=t.GetEnd();x1,y1,x2,y2=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
  if t.GetLayer()==pcbnew.F_Cu or mm(t.GetLength())>0.4:
   print(t.GetLayerName(),f'{x1:.2f},{y1:.2f}->{x2:.2f},{y2:.2f}',round(mm(t.GetLength()),2),round(mm(t.GetWidth()),2))
