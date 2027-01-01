import pcbnew,sys
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
for n in sys.argv[1:]:
 print('===',n)
 for fp in b.GetFootprints():
  for p in fp.Pads():
   if p.GetNetname()==n:
    bb=p.GetBoundingBox(); print(' ',fp.GetReference()+'.'+p.GetNumber(),'pos',round(mm(p.GetPosition().x),2),round(mm(p.GetPosition().y),2),'bb',[round(v,2) for v in (mm(bb.GetX()),mm(bb.GetY()),mm(bb.GetX()+bb.GetWidth()),mm(bb.GetY()+bb.GetHeight()))])
