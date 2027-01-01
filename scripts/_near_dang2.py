import pcbnew,math
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
for net,cx,cy in [('3V3_SENSOR',3.05,26.1),('CM0_GLOBAL_EN',13.2,18.6)]:
 print('==',net)
 for t in b.GetTracks():
  if t.GetNetname()!=net or isinstance(t,pcbnew.PCB_VIA): continue
  s=t.GetStart();e=t.GetEnd();x1,y1,x2,y2=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
  if (min(x1,x2)-1<cx<max(x1,x2)+1 and min(y1,y2)-1<cy<max(y1,y2)+1) or math.hypot((x1+x2)/2-cx,(y1+y2)/2-cy)<2:
   print(t.GetLayerName(),f'{x1:.2f},{y1:.2f}->{x2:.2f},{y2:.2f}',round(mm(t.GetLength()),2))
