import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
for ref in ['F1','D1','D2','C1','C2','R13','R42','TP1']:
 fp=b.FindFootprintByReference(ref)
 print('==',ref)
 for p in fp.Pads(): print(' ',p.GetNumber(),p.GetNetname(),round(pcbnew.ToMM(p.GetPosition().x),2),round(pcbnew.ToMM(p.GetPosition().y),2),round(pcbnew.ToMM(p.GetSize().x),2),round(pcbnew.ToMM(p.GetSize().y),2))
