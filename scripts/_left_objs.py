import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
for ref in ['TP30','TP31','TP10','TP28','TP5','TP11','J6','J4','TP7','TP1','TP8']:
 f=b.FindFootprintByReference(ref)
 if not f: continue
 q=f.GetPosition(); cy=f.GetCourtyard(pcbnew.F_CrtYd); bb=cy.BBox() if cy.OutlineCount() else f.GetBoundingBox()
 print(ref,'pos',round(mm(q.x),1),round(mm(q.y),1),'rot',f.GetOrientationDegrees(),'bbox',round(mm(bb.GetX()),1),round(mm(bb.GetY()),1),round(mm(bb.GetX()+bb.GetWidth()),1),round(mm(bb.GetY()+bb.GetHeight()),1))
 for p in f.Pads(): print('  pad',p.GetNumber(),p.GetNetname(),round(mm(p.GetPosition().x),1),round(mm(p.GetPosition().y),1))
