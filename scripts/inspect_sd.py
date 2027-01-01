import pcbnew
fp=pcbnew.FootprintLoad('/usr/share/kicad/footprints/Connector_Card.pretty','microSD_HC_Hirose_DM3AT-SF-PEJM5')
bb=fp.GetBoundingBox(False,False)
print('bbox',round(pcbnew.ToMM(bb.GetLeft()),2),round(pcbnew.ToMM(bb.GetTop()),2),round(pcbnew.ToMM(bb.GetRight()),2),round(pcbnew.ToMM(bb.GetBottom()),2))
for g in fp.GraphicalItems():
 if g.GetLayerName() in ('F.Fab','F.CrtYd'):
  try:
   b=g.GetBoundingBox(); print(g.GetLayerName(),g.GetShapeStr() if hasattr(g,'GetShapeStr') else '',round(pcbnew.ToMM(b.GetLeft()),1),round(pcbnew.ToMM(b.GetTop()),1),round(pcbnew.ToMM(b.GetRight()),1),round(pcbnew.ToMM(b.GetBottom()),1))
  except Exception as e: pass
