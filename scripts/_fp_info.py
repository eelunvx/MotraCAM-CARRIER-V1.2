import pcbnew,sys,math
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
for ref in sys.argv[1:]:
 fp=b.FindFootprintByReference(ref)
 print('===',ref,'pos',round(mm(fp.GetPosition().x),3),round(mm(fp.GetPosition().y),3),'rot',fp.GetOrientationDegrees(),'layer',fp.GetLayerName(),'bbox',[round(v,2) for v in (mm(fp.GetBoundingBox().GetX()),mm(fp.GetBoundingBox().GetY()),mm(fp.GetBoundingBox().GetWidth()),mm(fp.GetBoundingBox().GetHeight()))])
 for p in fp.Pads():
  bb=p.GetBoundingBox(); print(' pad',p.GetNumber(),p.GetNetname(),'pos',round(mm(p.GetPosition().x),2),round(mm(p.GetPosition().y),2),'size',round(mm(p.GetSize().x),2),round(mm(p.GetSize().y),2),'bb',[round(v,2) for v in (mm(bb.GetX()),mm(bb.GetY()),mm(bb.GetWidth()),mm(bb.GetHeight()))],'layers',p.GetLayerSet().FmtHex())
