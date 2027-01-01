import pcbnew,math
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
pts={'isl2':(29.57,75.6),'isl40':(23.87,24.63),'isl8':(15.37,70.71)}
for name,(bx,by) in pts.items():
 print('====',name,bx,by);res=[]
 for t in b.GetTracks():
  if t.GetNetname()=='GND': continue
  if isinstance(t,pcbnew.PCB_VIA):
   q=t.GetPosition();x,y,r=mm(q.x),mm(q.y),mm(t.GetWidth())/2
   d=math.hypot(x-bx,y-by)-r
   if d<1.5: res.append((round(d,3),'via '+t.GetNetname(),round(x,2),round(y,2),round(r,2)))
  else:
   s=t.GetStart();e=t.GetEnd();x1,y1,x2,y2=mm(s.x),mm(s.y),mm(e.x),mm(e.y);r=mm(t.GetWidth())/2
   dx=x2-x1;dy=y2-y1;L2=dx*dx+dy*dy;tt=max(0,min(1,((bx-x1)*dx+(by-y1)*dy)/L2)) if L2 else 0
   d=math.hypot(bx-(x1+tt*dx),by-(y1+tt*dy))-r
   if d<1.5: res.append((round(d,3),'trk '+t.GetNetname()+('F' if t.GetLayer()==pcbnew.F_Cu else 'B'),round(x1,2),round(y1,2),round(x2,2),round(y2,2),round(r,2)))
 for fp in b.GetFootprints():
  for p in fp.Pads():
   if p.GetNetname()=='GND': continue
   bb=p.GetBoundingBox();x0,y0=mm(bb.GetX()),mm(bb.GetY());x1,y1=x0+mm(bb.GetWidth()),y0+mm(bb.GetHeight())
   dx=max(x0-bx,0,bx-x1);dy=max(y0-by,0,by-y1);d=math.hypot(dx,dy)
   if d<1.5: res.append((round(d,3),'pad '+fp.GetReference()+'.'+p.GetNumber()+' '+p.GetNetname(),round(x0,2),round(y0,2),round(x1,2),round(y1,2)))
 for x in sorted(res)[:10]: print(x)
