import pcbnew,sys
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
boxes={'isl2':(28.8,74.9,36.0,77.0),'isl40':(22.8,23.3,25.2,27.9),'isl8':(14.6,70.2,15.9,71.9)}
for name,(x0,y0,x1,y1) in boxes.items():
 print('====',name,(x0,y0,x1,y1))
 for t in b.GetTracks():
  if t.GetNetname()=='GND': continue
  if isinstance(t,pcbnew.PCB_VIA):
   q=t.GetPosition();x,y=mm(q.x),mm(q.y)
   if x0-0.5<=x<=x1+0.5 and y0-0.5<=y<=y1+0.5: print(' via',t.GetNetname(),round(x,2),round(y,2),'d',round(mm(t.GetWidth()),2))
  else:
   s=t.GetStart();e=t.GetEnd();xs,ys,xe,ye=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
   if max(xs,xe)>=x0-0.4 and min(xs,xe)<=x1+0.4 and max(ys,ye)>=y0-0.4 and min(ys,ye)<=y1+0.4:
    lay='F' if t.GetLayer()==pcbnew.F_Cu else 'B' if t.GetLayer()==pcbnew.B_Cu else str(t.GetLayer())
    print(' trk',t.GetNetname(),lay,round(xs,2),round(ys,2),'->',round(xe,2),round(ye,2),'w',round(mm(t.GetWidth()),3))
 for fp in b.GetFootprints():
  for p in fp.Pads():
   if p.GetNetname()=='GND': continue
   bb=p.GetBoundingBox();px0,py0=mm(bb.GetX()),mm(bb.GetY());px1,py1=px0+mm(bb.GetWidth()),py0+mm(bb.GetHeight())
   if px1>=x0-0.4 and px0<=x1+0.4 and py1>=y0-0.4 and py0<=y1+0.4:
    print(' pad',fp.GetReference()+'.'+p.GetNumber(),p.GetNetname(),f'({px0:.2f},{py0:.2f})-({px1:.2f},{py1:.2f})','F' if p.IsOnLayer(pcbnew.F_Cu) else '', 'B' if p.IsOnLayer(pcbnew.B_Cu) else '')
 # gnd through
 for t in b.GetTracks():
  if isinstance(t,pcbnew.PCB_VIA) and t.GetNetname()=='GND':
   q=t.GetPosition();x,y=mm(q.x),mm(q.y)
   if x0-1<=x<=x1+1 and y0-1<=y<=y1+1: print(' GNDvia',round(x,2),round(y,2))
 for fp in b.GetFootprints():
  for p in fp.Pads():
   if p.GetNetname()=='GND' and p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH,pcbnew.PAD_ATTRIB_NPTH):
    q=p.GetPosition();x,y=mm(q.x),mm(q.y)
    if x0-1<=x<=x1+1 and y0-1<=y<=y1+1: print(' GNDpth',fp.GetReference()+'.'+p.GetNumber(),round(x,2),round(y,2))
