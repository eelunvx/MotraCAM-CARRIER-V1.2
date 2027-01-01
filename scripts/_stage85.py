import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); L={'F':pcbnew.F_Cu,'B':pcbnew.B_Cu,'I2':pcbnew.In2_Cu}
def line(net,layer,w,pts):
 n=b.FindNet(net)
 for a,c in zip(pts,pts[1:]):
  t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[0]),pcbnew.FromMM(a[1]))); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(c[0]),pcbnew.FromMM(c[1]))); t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(L[layer]); t.SetNet(n); b.Add(t)
def via(net,x,y,d=0.6,drill=0.3):
 n=b.FindNet(net); v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))); v.SetWidth(pcbnew.FromMM(d)); v.SetDrill(pcbnew.FromMM(drill)); v.SetNet(n); b.Add(v)
via('CM0_3V3',30.0,26.0,0.5,0.3)
pts=[(30.0,26.0),(41.25,26.0),(41.25,25.75),(41.5,25.75),(41.5,25.25),(42.75,25.25),(42.75,23.5),(43.0,23.5),(43.0,23.0),(43.5,23.0),(43.5,22.75),(43.75,22.75),(43.75,22.5),(44.0,22.5),(44.0,22.25),(44.25,22.25),(44.25,15.5),(54.25,15.5),(54.25,8.25),(56.25,8.25),(56.25,3.5),(67.0,3.5),(67.0,3.0),(67.25,3.0),(67.25,2.75),(67.5,2.75),(67.5,1.75),(67.75,1.75),(67.75,1.5),(73.5,1.5),(73.5,18.75),(70.75,18.75),(70.75,23.25)]
line('CM0_3V3','I2',0.3,pts)
b.Save('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
