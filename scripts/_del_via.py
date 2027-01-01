import pcbnew,sys
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
net=sys.argv[1]; x=float(sys.argv[2]); y=float(sys.argv[3]); hit=[]
for t in list(b.GetTracks()):
 if isinstance(t,pcbnew.PCB_VIA) and t.GetNetname()==net:
  p=t.GetPosition()
  if abs(mm(p.x)-x)<0.05 and abs(mm(p.y)-y)<0.05: hit.append(t)
for t in hit: b.Remove(t)
b.Save('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); print('removed',len(hit))
