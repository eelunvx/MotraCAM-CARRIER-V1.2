import pcbnew
b=pcbnew.LoadBoard('/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb');mm=pcbnew.ToMM
for f in b.GetFootprints():
 x,y=mm(f.GetPosition().x),mm(f.GetPosition().y)
 if 50<=x<=72 and 38<=y<=54:
  bb=f.GetBoundingBox(False,False)
  print(f.GetReference(),f.GetValue()[:20],round(x,2),round(y,2),'bbox',round(mm(bb.GetLeft()),2),round(mm(bb.GetTop()),2),round(mm(bb.GetRight()),2),round(mm(bb.GetBottom()),2))
