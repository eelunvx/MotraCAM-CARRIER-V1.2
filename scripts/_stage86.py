import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); L={'F':pcbnew.F_Cu,'B':pcbnew.B_Cu,'I2':pcbnew.In2_Cu}; mm=pcbnew.ToMM
for t in list(b.GetTracks()):
 if not isinstance(t,pcbnew.PCB_VIA) and t.GetNetname()=='FB_5V' and t.GetLayer()==pcbnew.B_Cu:
  s=t.GetStart();e=t.GetEnd();x1,y1,x2,y2=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
  if abs(min(x1,x2)-49.2)<0.02 and abs(max(x1,x2)-57.5)<0.02 and abs(y1-22.4)<0.02 and abs(y2-22.4)<0.02:
   b.Remove(t); print('removed FB_5V seg')
def line(net,layer,w,pts):
 n=b.FindNet(net)
 for a,c in zip(pts,pts[1:]):
  t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[0]),pcbnew.FromMM(a[1]))); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(c[0]),pcbnew.FromMM(c[1]))); t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(L[layer]); t.SetNet(n); b.Add(t)
def via(net,x,y,d=0.6,drill=0.3):
 n=b.FindNet(net); v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))); v.SetWidth(pcbnew.FromMM(d)); v.SetDrill(pcbnew.FromMM(drill)); v.SetNet(n); b.Add(v)
line('FB_5V','B',0.15,[(49.2,22.4),(52.9,22.4),(53.35,21.8),(54.4,21.8),(54.85,22.4),(57.5,22.4)])
line('COMP_BUCK','F',0.1,[(57.5,6.13),(59.55,6.13),(59.55,8.45),(59.35,8.5)])
via('COMP_BUCK',59.35,8.5,0.5,0.3)
line('COMP_BUCK','B',0.2,[(59.35,8.5),(58.8,8.8),(58.8,12.0),(59.0,12.0),(59.0,22.2),(58.8,22.2),(58.8,22.4),(58.4,22.4),(58.4,22.6),(58.0,22.6),(58.0,22.8),(54.6,22.8),(53.88,22.36)])
via('COMP_BUCK',53.88,22.36,0.5,0.3)
b.Save('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
