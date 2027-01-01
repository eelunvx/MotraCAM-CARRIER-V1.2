import pcbnew,sys,math
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
x0,y0,r=map(float,sys.argv[1:4]); ignore=set(sys.argv[4:])
def near(ax0,ay0,ax1,ay1):
 return max(ax0,ax1)>=x0-r and min(ax0,ax1)<=x0+r and max(ay0,ay1)>=y0-r and min(ay0,ay1)<=y0+r
print('--- PADS ---')
for fp in b.GetFootprints():
 for p in fp.Pads():
  bb=p.GetBoundingBox(); ax,ay=mm(bb.GetX()),mm(bb.GetY()); aw,ah=mm(bb.GetWidth()),mm(bb.GetHeight())
  if near(ax,ay,ax+aw,ay+ah) and p.GetNetname() not in ignore:
   print(f"{fp.GetReference()}.{p.GetNumber():4s} {p.GetNetname():18s} bb=({ax:.2f},{ay:.2f})-({ax+aw:.2f},{ay+ah:.2f}) {'F' if p.IsOnLayer(pcbnew.F_Cu) else ''}{'B' if p.IsOnLayer(pcbnew.B_Cu) else ''}")
print('--- TRACKS ---')
for t in b.GetTracks():
 if t.GetNetname() in ignore: continue
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition(); x,y=mm(q.x),mm(q.y)
  if near(x,y,x,y): print(f"VIA {t.GetNetname():18s} ({x:.2f},{y:.2f}) d={mm(t.GetWidth()):.2f}")
 else:
  s=t.GetStart();e=t.GetEnd(); xs,ys,xe,ye=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
  if near(xs,ys,xe,ye):
   lay='F' if t.GetLayer()==pcbnew.F_Cu else 'B'
   print(f"{lay} {t.GetNetname():18s} ({xs:.2f},{ys:.2f})->({xe:.2f},{ye:.2f}) w={mm(t.GetWidth()):.3f}")
