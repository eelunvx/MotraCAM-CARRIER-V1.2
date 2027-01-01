import pcbnew
b=pcbnew.LoadBoard('/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'); mm=pcbnew.ToMM
for i,z in enumerate(b.Zones()):
 print(i,'zone?',z.GetIsRuleArea(),'net',z.GetNetname(),'layers',z.GetLayerSet().Seq(),'priority',z.GetAssignedPriority())
 if z.GetIsRuleArea(): continue
 poly=z.Outline(); print(' outlines',poly.OutlineCount())
 for oi in range(poly.OutlineCount()):
  o=poly.Outline(oi); print('  pts',[(round(mm(o.CPoint(k).x),2),round(mm(o.CPoint(k).y),2)) for k in range(o.PointCount())])
