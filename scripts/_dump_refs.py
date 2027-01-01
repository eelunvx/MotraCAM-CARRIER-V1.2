import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
for ref in ['U1','D3','L1','C5','C6','C7','C8','C3','R1','R2','R3','R4','R5','R6','R20','R21','J2']:
 fp=b.FindFootprintByReference(ref)
 print('==',ref)
 for p in fp.Pads():
  print(' ',p.GetNumber(),p.GetNetname(),round(pcbnew.ToMM(p.GetPosition().x),2),round(pcbnew.ToMM(p.GetPosition().y),2),round(pcbnew.ToMM(p.GetSize().x),2),round(pcbnew.ToMM(p.GetSize().y),2))
