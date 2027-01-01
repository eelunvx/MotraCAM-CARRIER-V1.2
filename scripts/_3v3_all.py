import pcbnew,math
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
ps=[]
for fp in b.GetFootprints():
 for p in fp.Pads():
  if p.GetNetname()=='3V3_SENSOR':
   q=p.GetPosition();x,y=mm(q.x),mm(q.y); ps.append((math.hypot(x-3,y-25),fp.GetReference()+'.'+p.GetNumber(),x,y))
for d,r,x,y in sorted(ps)[:18]: print(r,round(x,2),round(y,2),round(d,1))
