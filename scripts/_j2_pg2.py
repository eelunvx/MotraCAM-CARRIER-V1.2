import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); mm=pcbnew.ToMM
nc=b.FindNet('PG_5V').GetNetCode()
for t in b.GetTracks():
 if t.GetNetCode()!=nc: continue
 if isinstance(t,pcbnew.PCB_VIA):
  p=t.GetPosition(); x,y=mm(p.x),mm(p.y)
  if 35<=x<=43 and 65<=y<=73: print('V',round(x,2),round(y,2))
 else:
  s=t.GetStart(); e=t.GetEnd(); sx,sy,ex,ey=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
  L=((sx-ex)**2+(sy-ey)**2)**0.5
  if max(sx,ex)>=35 and min(sx,ex)<=43 and max(sy,ey)>=65 and min(sy,ey)<=73 and L>0.2:
   print('F' if t.GetLayer()==pcbnew.F_Cu else 'B',round(sx,2),round(sy,2),'->',round(ex,2),round(ey,2),round(L,2))
