import pcbnew, json, os
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
net=os.environ['NET']
data=json.load(open(os.environ['JSON']))
nobj=None
for fp in b.GetFootprints():
 for p in fp.Pads():
  if p.GetNetname()==net: nobj=p.GetNet(); break
 if nobj is not None: break
assert nobj is not None, net
for t in data:
 if t['via']:
  v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(t['x'],t['y'])); v.SetWidth(t['w']); v.SetDrill(t['drill']); v.SetLayerPair(t['l1'],t['l2']); v.SetNet(nobj); b.Add(v)
 else:
  tr=pcbnew.PCB_TRACK(b); tr.SetStart(pcbnew.VECTOR2I(t['x1'],t['y1'])); tr.SetEnd(pcbnew.VECTOR2I(t['x2'],t['y2'])); tr.SetWidth(t['w']); tr.SetLayer(t['layer']); tr.SetNet(nobj); b.Add(tr)
b.Save('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
