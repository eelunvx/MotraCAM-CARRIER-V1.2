import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); mm=pcbnew.ToMM
x0,x1,y0,y1=38.8,40.8,70.0,76.0
print('PADS in box')
for fp in b.GetFootprints():
 for p in fp.Pads():
  bb=p.GetBoundingBox(); a,c,d,e=mm(bb.GetX()),mm(bb.GetX()+bb.GetWidth()),mm(bb.GetY()),mm(bb.GetY()+bb.GetHeight())
  if c>=x0 and a<=x1 and e>=y0 and d<=y1:
   print(fp.GetReference(),p.GetNumber(),p.GetNetname(),'bbox',round(a,2),round(c,2),round(d,2),round(e,2))
print('TRACKS F in box')
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA): continue
 if t.GetLayer()!=pcbnew.F_Cu: continue
 bb=t.GetBoundingBox(); a,c,d,e=mm(bb.GetX()),mm(bb.GetX()+bb.GetWidth()),mm(bb.GetY()),mm(bb.GetY()+bb.GetHeight())
 if c>=x0 and a<=x1 and e>=y0 and d<=y1:
  print(t.GetNetname(),round(a,2),round(d,2),round(c,2),round(e,2),round(mm(t.GetWidth()),2))
print('VIAS in box')
for t in b.GetTracks():
 if not isinstance(t,pcbnew.PCB_VIA): continue
 p=t.GetPosition(); x,y=mm(p.x),mm(p.y)
 if x0<=x<=x1 and y0<=y<=y1: print(t.GetNetname(),round(x,2),round(y,2))
