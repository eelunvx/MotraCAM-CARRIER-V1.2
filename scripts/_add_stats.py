import pcbnew, json, os
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
L={'F':pcbnew.F_Cu,'B':pcbnew.B_Cu,'I2':pcbnew.In2_Cu}
def add_line(net,layer,w,pts):
    n=b.FindNet(net)
    for a,c in zip(pts,pts[1:]):
        t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[0]),pcbnew.FromMM(a[1]))); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(c[0]),pcbnew.FromMM(c[1]))); t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(L[layer]); t.SetNet(n); b.Add(t)
def add_via(net,x,y,d=0.6,drill=0.3):
    n=b.FindNet(net); v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))); v.SetWidth(pcbnew.FromMM(d)); v.SetDrill(pcbnew.FromMM(drill)); v.SetNet(n); v.SetViaType(pcbnew.VIATYPE_THROUGH); b.Add(v)
if os.environ.get('TRACKS'):
    for item in json.loads(os.environ['TRACKS']):
        add_line(item['net'],item['layer'],item['w'],item['pts'])
if os.environ.get('VIAS'):
    for item in json.loads(os.environ['VIAS']):
        add_via(item['net'],item['x'],item['y'],item.get('d',0.6),item.get('drill',0.3))
b.Save('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
print('ok')
