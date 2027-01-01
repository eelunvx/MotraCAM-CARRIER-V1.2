import pcbnew
b=pcbnew.LoadBoard('/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb');mm=pcbnew.ToMM
print('copperlayer',b.GetCopperLayerCount(),'tracks',len(list(b.GetTracks())),'zones',len(list(b.Zones())))
for z in b.Zones(): print('zone',z.GetZoneName(),z.GetNetname(),z.GetLayerName(),mm(z.GetBoundingBox().GetWidth()),mm(z.GetBoundingBox().GetHeight()))
for r in ['U7','J5']:
 f=[x for x in b.GetFootprints() if x.GetReference()==r][0]
 print('\n',r,'pos',mm(f.GetPosition().x),mm(f.GetPosition().y),'orient',f.GetOrientationDegrees(),'FPID',f.GetFPIDAsString())
 for p in f.Pads():
  print(p.GetNumber(),p.GetNetname(),round(mm(p.GetPosition().x),2),round(mm(p.GetPosition().y),2),round(mm(p.GetSize().x),2),round(mm(p.GetDrillSize().x),2))
