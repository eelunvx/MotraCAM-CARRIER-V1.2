import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
for ref in ['U7','U10','U11','U15','R19','R29','R36','R45','C33','R43']:
 fp=b.FindFootprintByReference(ref)
 print('==',ref, 'center', round(pcbnew.ToMM(fp.GetPosition().x),1), round(pcbnew.ToMM(fp.GetPosition().y),1))
 for p in fp.Pads(): print(' ',p.GetNumber(),p.GetNetname(),round(pcbnew.ToMM(p.GetPosition().x),2),round(pcbnew.ToMM(p.GetPosition().y),2),round(pcbnew.ToMM(p.GetSize().x),2),round(pcbnew.ToMM(p.GetSize().y),2))
