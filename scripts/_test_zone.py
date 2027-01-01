import pcbnew
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'
b=pcbnew.LoadBoard(P)
for z in list(b.Zones()): b.Remove(z)
def mk(net,layer,x0,y0,x1,y1):
 z=pcbnew.ZONE(b); z.SetNet(b.FindNet(net)); z.SetLayer(layer); z.SetIsRuleArea(False)
 z.SetLocalClearance(pcbnew.FromMM(0.2)); z.SetMinThickness(pcbnew.FromMM(0.2)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
 poly=pcbnew.SHAPE_POLY_SET(); poly.NewOutline()
 for x,y in [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]: poly.Append(pcbnew.FromMM(x),pcbnew.FromMM(y))
 z.SetOutline(poly); b.Add(z)
mk('GND',pcbnew.In1_Cu,0.3,0.3,89.7,79.7)
mk('5V_CM0',pcbnew.In2_Cu,0.3,0.3,89.7,79.7)
print('added',len(list(b.Zones())))
b.Save('/work/audit/_test_zone_added.kicad_pcb'); print('saved')
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones()); print('filled')
b.Save('/work/audit/_test_zone_filled.kicad_pcb'); print('done')
