import pcbnew,math
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
for vx,vy,net in [(10.15,15.85,'CM0_RUN_PG'),(7.0,30.0,'CSI_D2_P')]:
 print('==',net,vx,vy)
 for t in b.GetTracks():
  if t.GetNetname()!=net or isinstance(t,pcbnew.PCB_VIA): continue
  s=t.GetStart();e=t.GetEnd();x1,y1,x2,y2=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
  d=min(math.hypot(x1-vx,y1-vy),math.hypot(x2-vx,y2-vy))
  if d<0.4: print(' ',t.GetLayerName(),f'{x1:.2f},{y1:.2f}->{x2:.2f},{y2:.2f}',round(d,2))
