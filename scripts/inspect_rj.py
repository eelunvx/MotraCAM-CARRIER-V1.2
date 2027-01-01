import pcbnew
for lib,name in [('/work/lib/MotraCAM.pretty','RJ45_Amphenol_RJHSE5380'),('/work/lib/MotraCAM.pretty','USB_C_Receptacle_HRO_TYPE-C-31-M-12'),('/usr/share/kicad/footprints/Connector_Card.pretty','microSD_HC_Hirose_DM3AT-SF-PEJM5')]:
 fp=pcbnew.FootprintLoad(lib,name)
 print('==',name)
 for p in fp.Pads():
  print('pad',p.GetNumber(),p.GetAttribute(),round(pcbnew.ToMM(p.GetPosition().x),2),round(pcbnew.ToMM(p.GetPosition().y),2),round(pcbnew.ToMM(p.GetSize().x),2),round(pcbnew.ToMM(p.GetSize().y),2),p.GetLayerName())
 bb=fp.GetBoundingBox(False,False)
 print('bbox_no_text',round(pcbnew.ToMM(bb.GetLeft()),2),round(pcbnew.ToMM(bb.GetTop()),2),round(pcbnew.ToMM(bb.GetRight()),2),round(pcbnew.ToMM(bb.GetBottom()),2))
