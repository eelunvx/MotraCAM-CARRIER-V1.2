import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); mm=pcbnew.ToMM
pts=[(45.68,73.3),(29.65,75.68),(18.39,69.94),(24.68,59.84),(19.81,63.68)]
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition(); x,y=mm(q.x),mm(q.y)
  for a,c in pts:
   if abs(x-a)<0.5 and abs(y-c)<0.5: print('near',a,c,'->',t.GetNetname(),round(x,2),round(y,2))
