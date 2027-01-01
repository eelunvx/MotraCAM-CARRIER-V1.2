import pcbnew,sys
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
net=sys.argv[1]
for i,z in enumerate(b.Zones()):
 if z.GetNetname()!=net: continue
 if z.GetIsRuleArea(): continue
 bb=z.GetBoundingBox(); print(i,z.GetLayerName(),'bbox %.1f,%.1f-%.1f,%.1f'%(mm(bb.GetLeft()),mm(bb.GetTop()),mm(bb.GetRight()),mm(bb.GetBottom())),'area?',round(z.GetFilledArea()/1e12,1))
