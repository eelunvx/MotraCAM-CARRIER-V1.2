import pcbnew
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'
b=pcbnew.LoadBoard(P); V=pcbnew.VECTOR2I; FM=pcbnew.FromMM; mm=pcbnew.ToMM
# move PCB title text
for d in b.GetDrawings():
 if isinstance(d,pcbnew.PCB_TEXT) or d.GetClass()=='PCB_TEXT':
  if 'MotraCAM' in d.GetText():
   d.SetText('MotraCAM-CARRIER-V1.2'); d.SetPosition(V(FM(55),FM(76.8))); print('text moved')
moves={'U3':(15,69.5),'D5':(8,71.7),'U4':(10.5,39.7),'U8':(66,51.3),'U14':(66,28.7),'U2':(23,71.9),'U1':(56,10.3)}
for f in b.GetFootprints():
 r=f.GetReference()
 if r in moves:
  x,y=moves[r]; f.Reference().SetPosition(V(FM(x),FM(y)))
b.Save(P)
