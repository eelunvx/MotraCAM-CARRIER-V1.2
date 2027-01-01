import pcbnew
b=pcbnew.LoadBoard('/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb');mm=pcbnew.ToMM
for f in b.GetFootprints():
 x,y=mm(f.GetPosition().x),mm(f.GetPosition().y)
 if (60<=x<=90 and 0<=y<=32) or (38<=x<=56 and 0<=y<=22):
  print(f.GetReference(), f.GetValue(), round(x,2),round(y,2), round(mm(f.GetBoundingBox(False,False).GetLeft()),2),round(mm(f.GetBoundingBox(False,False).GetTop()),2),round(mm(f.GetBoundingBox(False,False).GetRight()),2),round(mm(f.GetBoundingBox(False,False).GetBottom()),2))
