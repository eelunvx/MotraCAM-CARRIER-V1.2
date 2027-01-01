import pcbnew
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'
b=pcbnew.LoadBoard(P)
for f in b.GetFootprints():
 if f.GetReference() in {'D3','U11','J4','J1','U7'} and f.Reference().GetLayer()!=pcbnew.F_Fab:
  f.Reference().SetLayer(pcbnew.F_Fab)
b.Save(P)
