import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
for ref in ['U2','U3','U4','C9','C11','C12','C13','C14','C15','C16','C17','C18','C19','C20','C21','C22','C23','C24','R7','R8','R10','R11','R12','R14','R15','R16','R17','R18','R19','R26']:
 fp=b.FindFootprintByReference(ref)
 print('==',ref)
 for p in fp.Pads(): print(' ',p.GetNumber(),p.GetNetname(),round(pcbnew.ToMM(p.GetPosition().x),2),round(pcbnew.ToMM(p.GetPosition().y),2),round(pcbnew.ToMM(p.GetSize().x),2),round(pcbnew.ToMM(p.GetSize().y),2))
