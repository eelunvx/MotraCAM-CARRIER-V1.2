import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');f=b.FindFootprintByReference('H1');mm=pcbnew.ToMM
cy=f.GetCourtyard(pcbnew.F_CrtYd); bb=cy.BBox(); print('H1',round(mm(bb.GetX()),1),round(mm(bb.GetY()),1),round(mm(bb.GetX()+bb.GetWidth()),1),round(mm(bb.GetY()+bb.GetHeight()),1))
