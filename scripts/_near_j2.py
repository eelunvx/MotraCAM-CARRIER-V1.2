import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
j2=b.FindFootprintByReference('J2')
print('J2 pos',mm(j2.GetPosition().x),mm(j2.GetPosition().y),j2.GetOrientationDegrees())
for p in j2.Pads():
 bb=p.GetBoundingBox()
 print(p.GetNumber(),p.GetNetname(),round(mm(p.GetPosition().x),2),round(mm(p.GetPosition().y),2),'bb',round(mm(bb.GetX()),2),round(mm(bb.GetY()),2),round(mm(bb.GetWidth()),2),round(mm(bb.GetHeight()),2),'attr',p.GetAttribute())
