import pcbnew
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'; b=pcbnew.LoadBoard(P); mm=pcbnew.FromMM; tom=pcbnew.ToMM
for d in b.GetDrawings():
 if hasattr(d,'GetText') and d.GetText()=='MotraCAM-CARRIER-V1.2':
  d.SetTextSize(pcbnew.VECTOR2I(mm(1.0),mm(1.0))); d.SetTextThickness(mm(0.15)); d.SetPosition(pcbnew.VECTOR2I(mm(55.0),mm(77.0)))
  d.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
  bb=d.GetBoundingBox(); print('new bbox',tom(bb.GetLeft()),tom(bb.GetTop()),tom(bb.GetRight()),tom(bb.GetBottom()))
print('save',b.Save('/work/audit/_polish_silk.kicad_pcb'))
