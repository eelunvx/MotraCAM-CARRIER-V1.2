import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
for idx in [10,25]:
 z=b.Zones()[idx]; poly=z.GetFilledPolysList(z.GetLayer())
 print('ZONE',idx)
 pts=[]
 for iy in range(0,161):
  for ix in range(0,161):
   x=45+ix*0.2; y=4+iy*0.12
   if x>73 or y>21.5: continue
   if poly.Contains(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))): pts.append((round(x,1),round(y,1)))
 print('  bbox', (min(p[0] for p in pts),min(p[1] for p in pts),max(p[0] for p in pts),max(p[1] for p in pts)) if pts else None)
 # print rows at y steps .5 from actual fill
 for y in [6,8,10,12,14,16,18,20,21]:
  xs=[p[0] for p in pts if abs(p[1]-y)<0.07]
  if xs: print('  y',y,'x',min(xs),'..',max(xs),'count',len(xs))
