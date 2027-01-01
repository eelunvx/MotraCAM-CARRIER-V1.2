import pcbnew,os
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); net=os.environ['NET']; n=0
for t in list(b.GetTracks()):
 if t.GetNetname()==net: b.Remove(t); n+=1
pcbnew.SaveBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb',b); print('removed',n,'of',net)
