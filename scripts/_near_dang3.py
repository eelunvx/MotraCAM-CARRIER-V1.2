import pcbnew,math
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA): continue
 n=t.GetNetname()
 if n not in ('3V3_SENSOR','CM0_GLOBAL_EN'): continue
 s=t.GetStart();e=t.GetEnd();x1,y1,x2,y2=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
 if (n=='3V3_SENSOR' and t.GetLayer()==pcbnew.B_Cu and min(x1,x2)<3.2 and 25<y1<27 and 25<y2<27) or (n=='CM0_GLOBAL_EN' and t.GetLayer()==pcbnew.F_Cu and 12.5<min(x1,x2)<18 and max(x1,x2)<18 and 17<min(y1,y2) and max(y1,y2)<20.5):
  print(n,t.GetLayerName(),f'{x1:.2f},{y1:.2f}->{x2:.2f},{y2:.2f}',round(mm(t.GetLength()),2))
