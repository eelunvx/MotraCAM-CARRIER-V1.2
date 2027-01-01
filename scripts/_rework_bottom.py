import pcbnew
P='/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb';b=pcbnew.LoadBoard(P);mm=pcbnew.ToMM
F=pcbnew.F_Cu
def V(x,y): return pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
def eqp(p,x,y,t=0.03): return abs(p[0]-x)<t and abs(p[1]-y)<t
rem=[]
for t in list(b.GetTracks()):
 n=t.GetNetname()
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition();p=(mm(q.x),mm(q.y))
  if (n=='CSI_D1_N' and eqp(p,4.3,30,0.05)) or (n=='CSI_D1_P' and eqp(p,5.2,30,0.05)) or (n=='CSI_D2_N' and eqp(p,6.1,30,0.05)):
   rem.append((t,'via '+n))
 else:
  if t.GetLayer()!=F: continue
  s=t.GetStart();e=t.GetEnd();p=(mm(s.x),mm(s.y));q=(mm(e.x),mm(e.y))
  if n=='CSI_D1_N' and ((eqp(p,0.65,29.75) and eqp(q,4.3,29.75)) or (eqp(p,4.3,29.75) and eqp(q,4.3,30.0))): rem.append((t,'seg D1N'))
  if n=='CSI_D1_P' and ((eqp(p,1.0,29.4) and eqp(q,5.2,29.4)) or (eqp(p,5.2,29.4) and eqp(q,5.2,30.0))): rem.append((t,'seg D1P'))
  if n=='CSI_D2_N' and ((eqp(p,1.35,29.05) and eqp(q,6.1,29.05)) or (eqp(p,6.1,29.05) and eqp(q,6.1,30.0))): rem.append((t,'seg D2N'))
for t,m in rem: print('REM',m); b.Remove(t)
def net(n): return b.FindNet(n)
def trk(n,x1,y1,x2,y2,w=0.15):
 t=pcbnew.PCB_TRACK(b);t.SetStart(V(x1,y1));t.SetEnd(V(x2,y2));t.SetLayer(F);t.SetWidth(pcbnew.FromMM(w));t.SetNet(net(n));b.Add(t)
def via(n,x,y,w=0.6,d=0.3):
 v=pcbnew.PCB_VIA(b);v.SetPosition(V(x,y));v.SetWidth(pcbnew.FromMM(w));v.SetDrill(pcbnew.FromMM(d));v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu);v.SetNet(net(n));b.Add(v)
# D1N shift
trk('CSI_D1_N',0.65,29.75,0.65,30.025); trk('CSI_D1_N',0.65,30.025,4.3,30.025); trk('CSI_D1_N',4.3,30.025,4.3,30.25); via('CSI_D1_N',4.3,30.25)
# D1P shift
trk('CSI_D1_P',1.0,29.4,1.0,29.65); trk('CSI_D1_P',1.0,29.65,5.2,29.65); trk('CSI_D1_P',5.2,29.65,5.2,30.25); via('CSI_D1_P',5.2,30.25)
# D2N shift
trk('CSI_D2_N',1.35,29.05,1.35,29.275); trk('CSI_D2_N',1.35,29.275,6.1,29.275); trk('CSI_D2_N',6.1,29.275,6.1,30.25); via('CSI_D2_N',6.1,30.25)
# SCL escape lane
trk('I2C_SCL_CM0',3.04,22.8,1.70,22.8); trk('I2C_SCL_CM0',1.70,22.8,1.70,28.9); trk('I2C_SCL_CM0',1.70,28.9,6.7,28.9)
pcbnew.SaveBoard(P,b);print('reworked')
