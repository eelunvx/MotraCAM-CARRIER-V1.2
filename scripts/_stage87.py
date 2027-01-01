import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); L={'F':pcbnew.F_Cu,'B':pcbnew.B_Cu,'I2':pcbnew.In2_Cu}; mm=pcbnew.ToMM
# 1) detour B USB_DN vertical x28.15 around U6.44 via and second via (move locally to x27.4)
rem=0
for t in list(b.GetTracks()):
 if isinstance(t,pcbnew.PCB_VIA) or t.GetNetname()!='USB_DN' or t.GetLayer()!=pcbnew.B_Cu: continue
 s=t.GetStart();e=t.GetEnd();x1,y1,x2,y2=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
 if abs(x1-28.15)<0.02 and abs(x2-28.15)<0.02 and min(y1,y2)>=57.44 and max(y1,y2)<=62.46:
  b.Remove(t); rem+=1
print('removed USB segs',rem)
b.Save('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
def line(net,layer,w,pts):
 n=b.FindNet(net)
 for a,c in zip(pts,pts[1:]):
  t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[0]),pcbnew.FromMM(a[1]))); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(c[0]),pcbnew.FromMM(c[1]))); t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(L[layer]); t.SetNet(n); b.Add(t)
def via(net,x,y,d=0.6,drill=0.3):
 n=b.FindNet(net); v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))); v.SetWidth(pcbnew.FromMM(d)); v.SetDrill(pcbnew.FromMM(drill)); v.SetNet(n); b.Add(v)
line('USB_DN','B',0.15,[(28.15,57.45),(27.4,57.9),(27.4,62.0),(28.15,62.45)])
# 2) CAM_GPIO: U6.44 via-in-pad -> B corridor -> via (28,61.2)
via('CAM_GPIO',28.0,58.85,0.5,0.3)
line('CAM_GPIO','B',0.2,[(28.0,58.85),(27.85,59.05),(27.85,61.0),(28.0,61.2)])
via('CAM_GPIO',28.0,61.2,0.5,0.3)
# 3) move TP33 near via and route on F
tp=[f for f in b.GetFootprints() if f.GetReference()=='TP33'][0]; tp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(31.0),pcbnew.FromMM(61.3))); print('moved TP33')
line('CAM_GPIO','F',0.25,[(28.0,61.2),(28.0,62.05),(30.7,62.05),(30.7,61.7)])
b.Save('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
