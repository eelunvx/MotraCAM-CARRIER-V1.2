import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
def findtrack(net,p1,p2):
 for t in b.GetTracks():
  if isinstance(t,pcbnew.PCB_VIA) or t.GetNetname()!=net or t.GetLayer()!=pcbnew.B_Cu: continue
  s=t.GetStart();e=t.GetEnd();a=(mm(s.x),mm(s.y));c=(mm(e.x),mm(e.y))
  if (abs(a[0]-p1[0])<.02 and abs(a[1]-p1[1])<.02 and abs(c[0]-p2[0])<.02 and abs(c[1]-p2[1])<.02) or (abs(a[0]-p2[0])<.02 and abs(a[1]-p2[1])<.02 and abs(c[0]-p1[0])<.02 and abs(c[1]-p1[1])<.02):
   return t
 return None
def replace(net,p1,p2,path):
 t=findtrack(net,p1,p2);print(net,'found',t is not None)
 if not t: return False
 w=t.GetWidth();n=b.FindNet(net);b.Remove(t)
 for a,c in zip(path,path[1:]):
  tr=pcbnew.PCB_TRACK(b);tr.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[0]),pcbnew.FromMM(a[1])));tr.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(c[0]),pcbnew.FromMM(c[1])));tr.SetWidth(w);tr.SetLayer(pcbnew.B_Cu);tr.SetNet(n);b.Add(tr)
 return True
ok1=replace('CAM_RX_P',(23.6,25.0),(23.6,27.7),[(23.6,25.0),(23.6,26.0),(23.45,26.15),(23.45,26.85),(23.6,27.0),(23.6,27.7)])
ok2=replace('SD_DAT1',(24.3,24.1),(24.3,27.8),[(24.3,24.1),(24.3,26.0),(24.55,26.25),(24.55,26.75),(24.3,27.0),(24.3,27.8)])
print(ok1,ok2)
if ok1 and ok2:
 v=pcbnew.PCB_VIA(b);v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(24.0),pcbnew.FromMM(26.5)));v.SetWidth(pcbnew.FromMM(0.5));v.SetDrill(pcbnew.FromMM(0.3));v.SetViaType(pcbnew.VIATYPE_THROUGH);v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu);v.SetNet(b.FindNet('GND'));b.Add(v)
 pcbnew.SaveBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb',b)
