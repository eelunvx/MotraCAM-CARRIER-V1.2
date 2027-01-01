import pcbnew
b=pcbnew.LoadBoard('/work/audit/_stage74_j1_candidate.kicad_pcb');f=b.FindFootprintByReference('J1');mm=pcbnew.ToMM
cy=f.GetCourtyard(pcbnew.F_CrtYd); bb=cy.BBox() if cy.OutlineCount() else f.GetBoundingBox()
print('cy',round(mm(bb.GetX()),1),round(mm(bb.GetY()),1),round(mm(bb.GetX()+bb.GetWidth()),1),round(mm(bb.GetY()+bb.GetHeight()),1))
for p in f.Pads():
 q=p.GetPosition(); print(p.GetNumber(),round(mm(q.x),1),round(mm(q.y),1))
