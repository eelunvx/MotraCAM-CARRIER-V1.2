import pcbnew
b=pcbnew.LoadBoard('/work/audit/_stage73_final.kicad_pcb');mm=pcbnew.ToMM
for r in ['TP7','TP10','TP11','TP30','TP31']:
 fp=b.FindFootprintByReference(r); q=fp.GetPosition();cy=fp.GetCourtyard(pcbnew.F_CrtYd);bb=cy.BBox();print(r,fp.GetFPID().GetLibItemName(),round(mm(q.x),2),round(mm(q.y),2),'cy',round(mm(bb.GetX()),2),round(mm(bb.GetY()),2),round(mm(bb.GetX()+bb.GetWidth()),2),round(mm(bb.GetY()+bb.GetHeight()),2),'net',fp.FindPadByNumber('1').GetNetname() if fp.FindPadByNumber('1') else '')
