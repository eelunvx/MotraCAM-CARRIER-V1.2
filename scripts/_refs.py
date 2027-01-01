import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
for f in sorted(b.GetFootprints(),key=lambda x:x.GetReference()):
 r=f.GetReference()
 if r.startswith('J'):
  q=f.GetPosition(); print(r,f.GetValue(),f.GetFPIDAsString(),round(mm(q.x),1),round(mm(q.y),1),f.GetOrientationDegrees())
