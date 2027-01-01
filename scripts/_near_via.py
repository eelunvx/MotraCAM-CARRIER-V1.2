import pcbnew,math
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
for vx,vy in [(4.3,30),(5.2,30)]:
 print('\nNEAR',vx,vy)
 for t in b.GetTracks():
  if isinstance(t,pcbnew.PCB_VIA):
   q=t.GetPosition();x,y=mm(q.x),mm(q.y)
   if math.hypot(x-vx,y-vy)<2.5: print('VIA',t.GetNetname(),round(x,2),round(y,2),round(mm(t.GetWidth())/2,2))
  else:
   s=t.GetStart();e=t.GetEnd();x1,y1,x2,y2=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
   # dist point to seg
   dx=x2-x1;dy=y2-y1;L=dx*dx+dy*dy
   tt=max(0,min(1,((vx-x1)*dx+(vy-y1)*dy)/L)) if L else 0
   d=math.hypot(vx-(x1+tt*dx),vy-(y1+tt*dy))
   if d<2.5 and t.GetLayer() in (pcbnew.F_Cu,pcbnew.B_Cu): print(t.GetLayerName(),t.GetNetname(),f'{x1:.2f},{y1:.2f}->{x2:.2f},{y2:.2f}',round(d,2))
