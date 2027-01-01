import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); mm=pcbnew.ToMM
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition(); x,y=mm(q.x),mm(q.y)
  if 38.0<=x<=40.0 and 69.0<=y<=73.5: print('V',t.GetNetname(),round(x,2),round(y,2))
 else:
  if t.GetLayer()!=pcbnew.F_Cu: continue
  s=t.GetStart(); e=t.GetEnd(); sx,sy,ex,ey=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
  if max(sx,ex)>=38.0 and min(sx,ex)<=40.0 and max(sy,ey)>=69.0 and min(sy,ey)<=73.5 and ((sx-ex)**2+(sy-ey)**2)**0.5>0.12:
   print('F',t.GetNetname(),round(sx,2),round(sy,2),'->',round(ex,2),round(ey,2),'w',round(mm(t.GetWidth()),2))
