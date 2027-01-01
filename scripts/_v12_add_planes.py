import pcbnew
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'
b=pcbnew.LoadBoard(P)
# remove any existing board zones
for z in list(b.Zones()): b.Remove(z)
def add_zone(netname, layer, pts, name):
 z=pcbnew.ZONE(b); z.SetNet(b.FindNet(netname)); z.SetLayer(layer); z.SetIsRuleArea(False)
 z.SetZoneName(name); z.SetLocalClearance(pcbnew.FromMM(0.2)); z.SetMinThickness(pcbnew.FromMM(0.2))
 z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
 z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
 poly=pcbnew.SHAPE_POLY_SET(); poly.NewOutline()
 for x,y in pts: poly.Append(pcbnew.FromMM(x),pcbnew.FromMM(y))
 z.SetOutline(poly); b.Add(z)
add_zone('GND',pcbnew.In1_Cu,[(0.3,0.3),(89.7,0.3),(89.7,79.7),(0.3,79.7)],'GND_plane_In1')
add_zone('5V_BUCK',pcbnew.In2_Cu,[(0.3,0.3),(89.7,0.3),(89.7,20.0),(0.3,20.0)],'5V_BUCK_plane_In2_top')
add_zone('5V_CM0',pcbnew.In2_Cu,[(0.3,20.5),(89.7,20.5),(89.7,79.7),(0.3,79.7)],'5V_CM0_plane_In2_main')
print('zones',len(list(b.Zones())))
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
print('filled')
b.Save(P)
print('saved')
