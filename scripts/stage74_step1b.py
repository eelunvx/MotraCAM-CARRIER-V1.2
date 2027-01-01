import pcbnew
mm=pcbnew.ToMM; FM=pcbnew.FromMM
B='/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'
b=pcbnew.LoadBoard(B); tr=list(b.GetTracks()); rm=[]
for t in tr:
 if t.GetNetname()!='IGND': continue
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition()
  if abs(mm(q.x)-4.5)<0.05 and abs(mm(q.y)-27.35)<0.05: rm.append(t)
 else:
  s=t.GetStart();e=t.GetEnd(); x1,y1,x2,y2=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
  if t.GetLayer()==pcbnew.F_Cu and abs(x1-x2)<0.05 and abs(x1-4.5)<0.05 and 26.0<min(y1,y2)<26.1 and 27.3<max(y1,y2)<27.4: rm.append(t)
print('ignd rm',len(rm)); 
for t in rm: b.Remove(t)
ig=b.FindNet('IGND')
def track(layer,a,c,w=0.15):
 t=pcbnew.PCB_TRACK(b); t.SetLayer(layer); t.SetStart(pcbnew.VECTOR2I(FM(a[0]),FM(a[1]))); t.SetEnd(pcbnew.VECTOR2I(FM(c[0]),FM(c[1]))); t.SetWidth(FM(w)); t.SetNet(ig); b.Add(t)
track(pcbnew.F_Cu,(4.5,26.05),(3.2,26.05)); track(pcbnew.F_Cu,(3.2,26.05),(3.2,29.35)); track(pcbnew.F_Cu,(3.2,29.35),(3.2,30.0))
v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(FM(3.2),FM(30.0))); v.SetWidth(FM(0.5)); v.SetDrill(FM(0.3)); v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu); v.SetNet(ig); b.Add(v)
track(pcbnew.B_Cu,(3.2,30.0),(4.5,30.0)); track(pcbnew.B_Cu,(4.5,30.0),(4.5,29.35))
# note old B.Cu from 4.5,29.35 to 4.25,29.35 and vertical 4.5,27.35->29.35 still has hanging top at27.35; remove old B.Cu segment from4.5,27.35->29.35
for t in list(b.GetTracks()):
 if t.GetNetname()!='IGND' or isinstance(t,pcbnew.PCB_VIA) or t.GetLayer()!=pcbnew.B_Cu: continue
 s=t.GetStart();e=t.GetEnd(); x1,y1,x2,y2=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
 if abs(x1-x2)<0.05 and abs(x1-4.5)<0.05 and 27.3<min(y1,y2)<27.4 and 29.3<max(y1,y2)<29.4:
  b.Remove(t); print('removed old B segment')
pcbnew.SaveBoard(B,b); print('saved step1b')
