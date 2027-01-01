import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
net=b.FindNet('STROBE_SENSOR');target=None
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA) or t.GetNetname()!='STROBE_SENSOR' or t.GetLayer()!=pcbnew.B_Cu: continue
 s=t.GetStart();e=t.GetEnd();a=(mm(s.x),mm(s.y));c=(mm(e.x),mm(e.y))
 if (abs(a[0]-27.65)<0.01 and abs(a[1]-76.1)<0.01 and abs(c[0]-34.8)<0.01 and abs(c[1]-76.1)<0.01) or (abs(c[0]-27.65)<0.01 and abs(c[1]-76.1)<0.01 and abs(a[0]-34.8)<0.01 and abs(a[1]-76.1)<0.01):
  target=t;break
print('found',target is not None)
if target:
 w=target.GetWidth();b.Remove(target)
 segs=[((27.65,76.1),(27.80,76.25)),((27.80,76.25),(34.65,76.25)),((34.65,76.25),(34.8,76.1))]
 for p1,p2 in segs:
  tr=pcbnew.PCB_TRACK(b);tr.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(p1[0]),pcbnew.FromMM(p1[1])));tr.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(p2[0]),pcbnew.FromMM(p2[1])));tr.SetWidth(w);tr.SetLayer(pcbnew.B_Cu);tr.SetNet(net);b.Add(tr)
 pcbnew.SaveBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb',b)
