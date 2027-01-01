import pcbnew
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'; b=pcbnew.LoadBoard(P); mm=pcbnew.FromMM
def make_poly(pts):
 ps=pcbnew.SHAPE_POLY_SET(); ps.NewOutline()
 for x,y in pts: ps.Append(mm(x),mm(y))
 return ps
for z in b.Zones():
 if z.GetIsRuleArea(): continue
 nm=z.GetNetname()
 if nm=='5V_BUCK':
  pts=[(9.4,0.3),(89.7,0.3),(89.7,20.0),(9.4,20.0)]
  z.SetOutline(make_poly(pts)); print('5V_BUCK reshaped')
 elif nm=='5V_CM0':
  pts=[(0.3,18.0),(8.8,18.0),(8.8,20.5),(89.7,20.5),(89.7,79.7),(0.3,79.7)]
  z.SetOutline(make_poly(pts)); print('5V_CM0 peninsula added')
b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(P); print('saved')
