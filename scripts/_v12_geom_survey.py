import pcbnew
b=pcbnew.LoadBoard('/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb');mm=pcbnew.ToMM
for r in ['U6','J1','J2','J5','U3','U1','L1','J3']:
 f=[x for x in b.GetFootprints() if x.GetReference()==r][0]
 ps=list(f.Pads()); print('==',r,f.GetValue(),'pads',len(ps),'bbox',[round(mm(v),2) for v in [f.GetBoundingBox(False,False).GetLeft(),f.GetBoundingBox(False,False).GetTop(),f.GetBoundingBox(False,False).GetRight(),f.GetBoundingBox(False,False).GetBottom()]])
 for p in ps[:16]:
  bb=p.GetBoundingBox(); print(p.GetNumber(),p.GetNetname(),p.GetAttribute(),round(mm(p.GetPosition().x),2),round(mm(p.GetPosition().y),2),'size',round(mm(p.GetSize().x),2),round(mm(p.GetSize().y),2),'shape',p.GetShape())
