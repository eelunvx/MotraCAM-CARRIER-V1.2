import pcbnew,re
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
for fp in b.GetFootprints():
 ref=fp.GetReference()
 if re.match(r'^(C|R|TP)\d',ref):
  fp.Reference().SetVisible(False)
for d in b.GetDrawings():
 if isinstance(d,pcbnew.PCB_TEXT) and 'J1/J6 PACKAGE PENDING' in d.GetText():
  d.SetLayer(pcbnew.Dwgs_User)
for fp in b.GetFootprints():
 ref=fp.GetReference()
 if ref.startswith('H'):
  fp.Reference().SetVisible(False)
 if ref=='J5':
  for g in fp.GraphicalItems():
   if g.GetLayer()==pcbnew.F_SilkS:
    g.SetLayer(pcbnew.F_Fab)
b.Save('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
print('silk refs hidden/notes moved')
