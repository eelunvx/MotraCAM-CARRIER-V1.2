import pcbnew
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'
b=pcbnew.LoadBoard(P)
for f in b.GetFootprints():
 if f.GetReference()=='D2' and f.Reference().GetLayer()!=pcbnew.F_Fab:
  f.Reference().SetLayer(pcbnew.F_Fab)
b.Save(P)
