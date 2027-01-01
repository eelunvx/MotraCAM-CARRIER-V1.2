import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); L={'F':pcbnew.F_Cu,'B':pcbnew.B_Cu,'I2':pcbnew.In2_Cu}; mm=pcbnew.ToMM
# 1) remove 5V_CM0 via at (40.75,61.30) and its short F stub (40.75,61.30)->(41.15,61.30)
for t in list(b.GetTracks()):
 if isinstance(t,pcbnew.PCB_VIA):
  p=t.GetPosition()
  if t.GetNetname()=='5V_CM0' and abs(mm(p.x)-40.75)<0.02 and abs(mm(p.y)-61.30)<0.02:
   b.Remove(t); print('removed via')
 elif t.GetNetname()=='5V_CM0' and t.GetLayer()==pcbnew.F_Cu:
  s=t.GetStart();e=t.GetEnd(); x1,y1,x2,y2=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
  if abs(x1-40.75)<0.02 and abs(y1-61.30)<0.02 and abs(x2-41.15)<0.02 and abs(y2-61.30)<0.02:
   b.Remove(t); print('removed F stub')
 elif t.GetNetname()=='5V_CM0' and t.GetLayer()==pcbnew.B_Cu:
  s0=t.GetStart();e0=t.GetEnd(); a1,b1,a2,b2=mm(s0.x),mm(s0.y),mm(e0.x),mm(e0.y)
  if abs(a1-40.75)<0.02 and abs(b1-60.5)<0.02 and abs(a2-40.75)<0.02 and abs(b2-61.3)<0.02:
   b.Remove(t); print('removed B vertical')
def line(net,layer,w,pts):
 n=b.FindNet(net)
 for a,c in zip(pts,pts[1:]):
  t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[0]),pcbnew.FromMM(a[1]))); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(c[0]),pcbnew.FromMM(c[1]))); t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(L[layer]); t.SetNet(n); b.Add(t)
def via(net,x,y,d=0.6,drill=0.3):
 n=b.FindNet(net); v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))); v.SetWidth(pcbnew.FromMM(d)); v.SetDrill(pcbnew.FromMM(drill)); v.SetNet(n); b.Add(v)
line('5V_CM0','B',0.25,[(40.75,60.5),(42.3,60.5),(42.6,60.4)])
# 2) C37.1 F escape -> via at (29.4,61.4)
line('CM0_3V3','F',0.25,[(29.13,64.055),(29.4,61.4)])
via('CM0_3V3',29.4,61.4,0.6,0.3)
# 3) B.Cu corridor below SHUTTER y62.1 to via at (45.2,61.85) into In2 zone11
line('CM0_3V3','B',0.15,[(29.4,61.4),(29.65,61.72),(44.9,61.72),(45.2,61.9)])
via('CM0_3V3',45.2,61.9,0.5,0.3)
via('GND',50.0,61.8,0.5,0.3)
b.Save('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
