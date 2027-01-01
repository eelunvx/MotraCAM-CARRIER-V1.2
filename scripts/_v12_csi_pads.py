import pcbnew
b=pcbnew.LoadBoard('/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'); mm=pcbnew.ToMM
for fp in b.GetFootprints():
 for p in fp.Pads():
  if p.GetNetname().startswith(('CSI_','CAM_RX','CAM_TX')):
   q=p.GetPosition(); bb=p.GetBoundingBox(); print(fp.GetReference(),fp.GetValue(),p.GetNumber(),p.GetNetname(),round(mm(q.x),2),round(mm(q.y),2),'bbox',round(mm(bb.GetLeft()),2),round(mm(bb.GetTop()),2),round(mm(bb.GetRight()),2),round(mm(bb.GetBottom()),2))
