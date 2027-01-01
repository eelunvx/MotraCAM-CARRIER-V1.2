import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); L={'F':pcbnew.F_Cu,'B':pcbnew.B_Cu,'I2':pcbnew.In2_Cu}
def line(net,layer,w,pts):
 n=b.FindNet(net)
 for a,c in zip(pts,pts[1:]):
  t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[0]),pcbnew.FromMM(a[1]))); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(c[0]),pcbnew.FromMM(c[1]))); t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(L[layer]); t.SetNet(n); b.Add(t)
def via(net,x,y,d=0.6,drill=0.3):
 n=b.FindNet(net); v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))); v.SetWidth(pcbnew.FromMM(d)); v.SetDrill(pcbnew.FromMM(drill)); v.SetNet(n); b.Add(v)
# U6.41 via-in-pad -> B short link -> via to In2 5V_CM0 area -> In2 CM0 track to C37 via
via('CM0_3V3',25.0,58.85,0.5,0.3)
line('CM0_3V3','B',0.2,[(25.0,58.85),(26.45,59.65)])
via('CM0_3V3',26.45,59.65,0.5,0.3)
line('CM0_3V3','I2',0.4,[(26.45,59.65),(29.4,61.4)])
b.Save('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
