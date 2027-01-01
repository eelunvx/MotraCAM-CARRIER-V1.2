import pcbnew
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'; b=pcbnew.LoadBoard(P)
rm={'EN_DBG','SHUTTER_MCU'}; c=0
for t in list(b.GetTracks()):
 if t.GetNetname() in rm: b.Remove(t); c+=1
b.Save(P); print('removed',c)
