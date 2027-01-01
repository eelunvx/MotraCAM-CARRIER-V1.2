import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); mm=pcbnew.ToMM
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition(); x,y=mm(q.x),mm(q.y)
  if 37.5<=x<=41.5 and 69.5<=y<=73.5: print('V',t.GetNetname(),round(x,2),round(y,2))
 else:
  s=t.GetStart(); e=t.GetEnd(); sx,sy,ex,ey=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
  if max(sx,ex)>=37.5 and min(sx,ex)<=41.5 and max(sy,ey)>=69.5 and min(sy,ey)<=73.5 and ((sx-ex)**2+(sy-ey)**2)**0.5>0.12 and (t.GetLayer()==pcbnew.F_Cu or t.GetNetname().startswith('USB_')):
   print('F' if t.GetLayer()==pcbnew.F_Cu else 'B',t.GetNetname(),round(sx,2),round(sy,2),'->',round(ex,2),round(ey,2),'w',round(mm(t.GetWidth()),2))
