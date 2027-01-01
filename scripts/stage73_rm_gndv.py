import pcbnew
P='/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'; b=pcbnew.LoadBoard(P); mm=pcbnew.ToMM
bad=[(45.68,73.3),(29.65,75.68),(18.39,69.94),(24.68,59.84),(19.81,63.68)]
rem=0
for t in list(b.GetTracks()):
 if isinstance(t,pcbnew.PCB_VIA) and t.GetNetname()=='GND':
  q=t.GetPosition(); x,y=mm(q.x),mm(q.y)
  if any(abs(x-a)<0.05 and abs(y-bb)<0.05 for a,bb in bad): b.Remove(t); rem+=1
print('removed',rem)
b.Save(P)
