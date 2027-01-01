import pcbnew
b=pcbnew.LoadBoard('/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb');mm=pcbnew.ToMM
for r in ['C1','C2','TP7','C11','C15','C17','R14','R15','R46','TP7','U2','C14','C34','C23','R18','R7','R8','TP19']:
 f=[x for x in b.GetFootprints() if x.GetReference()==r][0]; bb=f.GetBoundingBox(False,False)
 print(r,f.GetValue(),round(mm(f.GetPosition().x),2),round(mm(f.GetPosition().y),2),'bbox',round(mm(bb.GetLeft()),2),round(mm(bb.GetTop()),2),round(mm(bb.GetRight()),2),round(mm(bb.GetBottom()),2))
