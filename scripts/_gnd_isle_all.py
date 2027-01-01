import pcbnew,sys
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
for z in b.Zones():
 if z.GetNetname()!='GND': continue
 L=z.GetLayer();name=z.GetZoneName()
 poly=z.GetFilledPolysList(L)
 # points with through GND
 pts=[]
 for t in b.GetTracks():
  if isinstance(t,pcbnew.PCB_VIA) and t.GetNetname()=='GND':
   q=t.GetPosition();pts.append((mm(q.x),mm(q.y),True))
 for fp in b.GetFootprints():
  for p in fp.Pads():
   if p.GetNetname()!='GND' or not p.IsOnLayer(L): continue
   bb=p.GetBoundingBox();x0,y0=mm(bb.GetX()),mm(bb.GetY());x1,y1=x0+mm(bb.GetWidth()),y0+mm(bb.GetHeight())
   pth=p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH,pcbnew.PAD_ATTRIB_NPTH)
   pts.append(((x0+x1)/2,(y0+y1)/2,pth))
 def inside(x,y): return poly.Contains(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y)))
 fl=[]
 for i in range(poly.OutlineCount()):
  o=poly.Outline(i);pp=[(mm(o.CPoint(k).x),mm(o.CPoint(k).y)) for k in range(o.PointCount())]
  xs=[p[0] for p in pp];ys=[p[1] for p in pp]
  found=[(x,y,th) for x,y,th in pts if min(xs)-.1<=x<=max(xs)+.1 and min(ys)-.1<=y<=max(ys)+.1 and inside(x,y)]
  if not any(th for _,_,th in found): fl.append((i,min(xs),min(ys),max(xs),max(ys)))
 print(name,'layer',L,'islands',poly.OutlineCount(),'floating',len(fl),fl[:5])
