import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
for ref in ['R21','R20']:
 fp=b.FindFootprintByReference(ref); print(ref,'layer',fp.GetLayerName(),'pos',mm(fp.GetPosition().x),mm(fp.GetPosition().y),'rot',fp.GetOrientationDegrees())
 for p in fp.Pads():
  q=p.GetPosition(); print(' pad',p.GetNumber(),p.GetNetname(),'layer',p.GetLayerSet().Seq()[:3],round(mm(q.x),2),round(mm(q.y),2),'size',round(mm(p.GetSize().x),2),round(mm(p.GetSize().y),2))
