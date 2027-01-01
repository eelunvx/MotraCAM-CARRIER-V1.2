import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
for i,z in enumerate(b.Zones()):
 bb=z.GetBoundingBox()
 try: area=z.GetFilledArea()/1e12
 except Exception: area=0
 print(i,z.GetNetname(),z.GetLayerName(),'area',round(area,2),'bbox',[round(v,1) for v in (mm(bb.GetX()),mm(bb.GetY()),mm(bb.GetX()+bb.GetWidth()),mm(bb.GetY()+bb.GetHeight()))],'rule',z.GetIsRuleArea(),'layer',z.GetLayer())
