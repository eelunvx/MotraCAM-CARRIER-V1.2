import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); n=b.FindNet('CM0_3V3')
pts=[(63.14,46.05),(63.7,44.5),(64.25,42.3),(64.65,40.8),(64.65,39.2),(64.6,37.3),(64.7,35.5),(65.8,34.2),(66.9,33.2),(67.65,32.05)]
for a,c in zip(pts,pts[1:]):
 t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[0]),pcbnew.FromMM(a[1]))); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(c[0]),pcbnew.FromMM(c[1]))); t.SetWidth(pcbnew.FromMM(0.3)); t.SetLayer(pcbnew.In2_Cu); t.SetNet(n); b.Add(t)
b.Save('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
