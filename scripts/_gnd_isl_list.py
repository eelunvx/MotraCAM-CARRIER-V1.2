import pcbnew,sys
P=sys.argv[1];b=pcbnew.LoadBoard(P);mm=pcbnew.ToMM
z=[z for z in b.Zones() if z.GetNetname()=='GND' and z.IsOnLayer(pcbnew.F_Cu)][0]
poly=z.GetFilledPolysList(pcbnew.F_Cu); out=[]
for i in range(poly.OutlineCount()):
 o=poly.Outline(i); pts=[(mm(o.CPoint(k).x),mm(o.CPoint(k).y)) for k in range(o.PointCount())]
 xs=[p[0] for p in pts]; ys=[p[1] for p in pts]; a=0
 for (x1,y1),(x2,y2) in zip(pts,pts[1:]+pts[:1]): a+=x1*y2-x2*y1
 a=abs(a)/2
 out.append((min(xs),min(ys),max(xs),max(ys),a))
for x0,y0,x1,y1,a in sorted(out): print(f'{x0:.1f},{y0:.1f}-{x1:.1f},{y1:.1f} {a:.1f}')
