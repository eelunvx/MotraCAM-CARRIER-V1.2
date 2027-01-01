import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
for ref in ['H1','J1']:
 fp=b.FindFootprintByReference(ref);cy=fp.GetCourtyard(pcbnew.F_CrtYd);bb=cy.BBox() if cy.OutlineCount() else fp.GetBoundingBox()
 print(ref,[round(mm(x),2) for x in (bb.GetX(),bb.GetY(),bb.GetX()+bb.GetWidth(),bb.GetY()+bb.GetHeight())])
