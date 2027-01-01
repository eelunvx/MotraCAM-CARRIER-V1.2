import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');bb=b.GetBoardEdgesBoundingBox();print([round(pcbnew.ToMM(x),2) for x in (bb.GetX(),bb.GetY(),bb.GetX()+bb.GetWidth(),bb.GetY()+bb.GetHeight())])
