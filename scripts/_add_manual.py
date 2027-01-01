import pcbnew, json, os, sys
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
F=pcbnew.F_Cu; B=pcbnew.B_Cu
net=os.environ['NET']; width=float(os.environ['WIDTH']); layer=os.environ.get('LAYER','F'); pts=json.loads(os.environ['PTS'])
n=b.FindNet(net)
for a,c in zip(pts,pts[1:]):
    t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[0]),pcbnew.FromMM(a[1]))); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(c[0]),pcbnew.FromMM(c[1]))); t.SetWidth(pcbnew.FromMM(width)); t.SetLayer(F if layer=='F' else B); t.SetNet(n); b.Add(t)
b.Save('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
print('added',len(pts)-1,'segs',net,width,layer)
