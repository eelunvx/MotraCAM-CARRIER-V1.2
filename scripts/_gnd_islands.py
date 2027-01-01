import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
def area(o):
 pts=[(mm(o.CPoint(k).x),mm(o.CPoint(k).y)) for k in range(o.PointCount())]
 return abs(sum(pts[i][0]*pts[(i+1)%len(pts)][1]-pts[(i+1)%len(pts)][0]*pts[i][1] for i in range(len(pts))))/2
for z in b.Zones():
 if z.GetNetname()=='GND' and z.GetLayer()==pcbnew.F_Cu:
  poly=z.GetFilledPolysList(z.GetLayer()); arr=[]
  for i in range(poly.OutlineCount()):
   o=poly.Outline(i); pts=[(mm(o.CPoint(k).x),mm(o.CPoint(k).y)) for k in range(o.PointCount())]; xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
   arr.append((area(o),min(xs),min(ys),max(xs),max(ys)))
  print('outlines',len(arr))
  for a in sorted(arr)[:12]: print(' area %.3f bbox (%.1f,%.1f)-(%.1f,%.1f)'%a)
