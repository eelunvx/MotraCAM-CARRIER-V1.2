import pcbnew,sys
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
net=sys.argv[1]; x0,y0,x1,y1=map(float,sys.argv[2:6])
for t in b.GetTracks():
 if t.GetNetname()!=net: continue
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition(); x,y=mm(q.x),mm(q.y)
  if x0<=x<=x1 and y0<=y<=y1: print('VIA',round(x,2),round(y,2),'d',round(mm(t.GetWidth()),2),'drill',round(mm(t.GetDrill()),2))
 else:
  s=t.GetStart();e=t.GetEnd(); xs,ys,xe,ye=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
  if max(xs,xe)>=x0 and min(xs,xe)<=x1 and max(ys,ye)>=y0 and min(ys,ye)<=y1:
   print('F' if t.GetLayer()==pcbnew.F_Cu else 'B',round(xs,2),round(ys,2),'->',round(xe,2),round(ye,2),'w',round(mm(t.GetWidth()),3))
