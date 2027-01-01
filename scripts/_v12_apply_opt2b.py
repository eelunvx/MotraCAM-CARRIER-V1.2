import pcbnew,json
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'
b=pcbnew.LoadBoard(P); V=pcbnew.VECTOR2I; FM=pcbnew.FromMM
pos=json.load(open('/work/audit/v12_opt2b_positions.json'))
for f in b.GetFootprints():
 r=f.GetReference()
 if r in pos:
  x,y=pos[r]; f.SetPosition(V(FM(x),FM(y)))
b.Save(P); print('applied',len(pos))
