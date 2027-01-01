import pcbnew,os
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
netname=os.environ['NET'];layername=os.environ['LAYER'];x0,y0,x1,y1=[float(v) for v in os.environ['BBOX'].split(',')]
gnd=b.FindNet(netname);lid=b.GetLayerID(layername)
z=pcbnew.ZONE(b);z.SetNet(gnd);z.SetLayer(lid);z.SetIsRuleArea(False)
z.SetZoneName(os.environ.get('ZNAME',netname+'_zone'))
z.SetLocalClearance(pcbnew.FromMM(float(os.environ.get('CLEAR','0.2'))));z.SetMinThickness(pcbnew.FromMM(0.2))
z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL);z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
try:z.SetAssignedPriority(int(os.environ.get('PRIORITY','1')))
except Exception as e:print('prio',e)
pts=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
poly=pcbnew.SHAPE_POLY_SET();poly.NewOutline()
for x,y in pts:poly.Append(pcbnew.FromMM(x),pcbnew.FromMM(y))
z.SetOutline(poly);b.Add(z)
pcbnew.ZONE_FILLER(b).Fill(b.Zones());b.Save('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
print('zone',netname,layername,x0,y0,x1,y1)
