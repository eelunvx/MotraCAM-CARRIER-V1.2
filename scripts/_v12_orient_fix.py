import pcbnew
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'
b=pcbnew.LoadBoard(P); V=pcbnew.VECTOR2I; FM=pcbnew.FromMM; mm=pcbnew.ToMM
for f in b.GetFootprints():
 r=f.GetReference()
 if r=='J1':
  f.SetOrientationDegrees(270); f.SetPosition(V(FM(5.0),FM(17.8)))
  print('J1 fixed',f.GetOrientationDegrees(),[(p.GetNumber(),round(mm(p.GetPosition().x),2),round(mm(p.GetPosition().y),2)) for p in f.Pads() if p.GetNumber() in ['1','15']])
 if r=='TP6':
  if f.GetLayer()!=pcbnew.F_Cu: f.Flip(f.GetPosition(),False)
  f.SetPosition(V(FM(6.0),FM(75.0)))
  print('TP6',b.GetLayerName(f.GetLayer()),round(mm(f.GetPosition().x),1),round(mm(f.GetPosition().y),1))
b.Save(P)
