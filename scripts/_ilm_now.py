import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); mm=pcbnew.ToMM
nc=b.FindNet('ILM_5V').GetNetCode()
for fp in b.GetFootprints():
 for p in fp.Pads():
  if p.GetNetCode()==nc:
   x,y=mm(p.GetPosition().x),mm(p.GetPosition().y)
   if 30<=x<=55 and 60<=y<=80: print('PAD',fp.GetReference(),p.GetNumber(),round(x,2),round(y,2))
for t in b.GetTracks():
 if t.GetNetCode()!=nc: continue
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition(); x,y=mm(q.x),mm(q.y)
  if 30<=x<=55 and 60<=y<=80: print('V',round(x,2),round(y,2))
 else:
  s=t.GetStart(); e=t.GetEnd(); sx,sy,ex,ey=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
  L=((sx-ex)**2+(sy-ey)**2)**0.5
  if max(sx,ex)>=30 and min(sx,ex)<=55 and max(sy,ey)>=60 and min(sy,ey)<=80 and L>0.15:
   print('F' if t.GetLayer()==pcbnew.F_Cu else 'B',round(sx,2),round(sy,2),'->',round(ex,2),round(ey,2),'L%.2f'%L)
