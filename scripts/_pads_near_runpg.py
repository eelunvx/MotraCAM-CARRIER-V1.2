import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
for fp in b.GetFootprints():
 for p in fp.Pads():
  q=p.GetPosition();x,y=mm(q.x),mm(q.y)
  if 15<x<24 and 20<y<30:
   print(fp.GetReference()+'.'+p.GetNumber(),p.GetNetname(),round(x,2),round(y,2))
