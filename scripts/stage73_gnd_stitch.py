import pcbnew, math
P='/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'; b=pcbnew.LoadBoard(P); mm=pcbnew.ToMM; F=pcbnew.F_Cu
z=[zz for zz in b.Zones() if zz.GetZoneName()=='GND_plane_F'][0]
ps=z.GetFilledPolysList(F)
# gather other-net copper shapes
pads=[]; segs=[]; vias=[]; holes=[]
for fp in b.GetFootprints():
 for p in fp.Pads():
  nc=p.GetNetCode(); n=p.GetNetname()
  if n=='GND': 
   if p.GetDrillSize().x>0:
    q=p.GetPosition(); holes.append((mm(q.x),mm(q.y),mm(max(p.GetDrillSize().x,p.GetDrillSize().y))/2))
   continue
  bb=p.GetBoundingBox(); pads.append((mm(bb.GetX()),mm(bb.GetY()),mm(bb.GetX()+bb.GetWidth()),mm(bb.GetY()+bb.GetHeight())))
  if p.GetDrillSize().x>0:
   q=p.GetPosition(); holes.append((mm(q.x),mm(q.y),mm(max(p.GetDrillSize().x,p.GetDrillSize().y))/2))
for t in b.GetTracks():
 if t.GetNetname()=='GND': continue
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition(); x,y=mm(q.x),mm(q.y); vias.append((x,y,mm(t.GetWidth())/2)); holes.append((x,y,mm(t.GetDrill())/2))
 else:
  if t.GetLayer() in (pcbnew.F_Cu,pcbnew.B_Cu):
   s=t.GetStart(); e=t.GetEnd(); segs.append((mm(s.x),mm(s.y),mm(e.x),mm(e.y),mm(t.GetWidth())/2))
   # only approximate both layers conservatively
def seg_dist(px,py,x1,y1,x2,y2):
 dx=x2-x1; dy=y2-y1; L=dx*dx+dy*dy
 if L==0: return math.hypot(px-x1,py-y1)
 t=max(0,min(1,((px-x1)*dx+(py-y1)*dy)/L)); cx=x1+t*dx; cy=y1+t*dy; return math.hypot(px-cx,py-cy)
def rect_dist(px,py,x0,y0,x1,y1):
 dx=max(x0-px,0,px-x1); dy=max(y0-py,0,py-y1); return math.hypot(dx,dy)
def ok(x,y):
 if x<0.7 or x>79.3 or y<0.7 or y>79.3: return False
 for x0,y0,x1,y1 in pads:
  if x0-1<=x<=x1+1 and y0-1<=y<=y1+1 and rect_dist(x,y,x0,y0,x1,y1)<0.5: return False
 for x1,y1,x2,y2,r in segs:
  if min(x1,x2)-2<=x<=max(x1,x2)+2 and min(y1,y2)-2<=y<=max(y1,y2)+2:
   if seg_dist(x,y,x1,y1,x2,y2)-r<0.5: return False
 for vx,vy,r in vias:
  if abs(x-vx)<2 and abs(y-vy)<2 and math.hypot(x-vx,y-vy)-r<0.5: return False
 for hx,hy,r in holes:
  if abs(x-hx)<2 and abs(y-hy)<2 and math.hypot(x-hx,y-hy)-r<0.55: return False
 return True
# pick islands NOVIA area>4
placed=[]
for i in range(ps.OutlineCount()):
 ch=ps.Outline(i); p2=[(mm(ch.CPoint(k).x),mm(ch.CPoint(k).y)) for k in range(ch.PointCount())]
 xs=[q[0] for q in p2]; ys=[q[1] for q in p2]; area=0
 for (x1,y1),(x2,y2) in zip(p2,p2[1:]+p2[:1]): area+=x1*y2-x2*y1
 area=abs(area)/2
 if area<4: continue
 def inside(x,y):
  ins=False; n=len(p2)
  for j in range(n):
   x1,y1=p2[j]; x2,y2=p2[(j+1)%n]
   if ((y1>y)!=(y2>y)) and x < (x2-x1)*(y-y1)/(y2-y1)+x1: ins=not ins
  return ins
 # skip islands containing existing gnd via/pad? check by point blocked not needed; only place if no GND via inside
 has=False
 for t in b.GetTracks():
  if isinstance(t,pcbnew.PCB_VIA) and t.GetNetname()=='GND':
   q=t.GetPosition()
   if inside(mm(q.x),mm(q.y)): has=True; break
 if has: continue
 found=None
 for y in [round(min(ys)+0.2+0.1*k,2) for k in range(int((max(ys)-min(ys)-0.4)/0.1)+1)]:
  if found: break
  for x in [round(min(xs)+0.2+0.1*k,2) for k in range(int((max(xs)-min(xs)-0.4)/0.1)+1)]:
   if inside(x,y) and ok(x,y): found=(x,y); break
 print('island',i,'area%.1f'%area,'bbox',round(min(xs),1),round(min(ys),1),round(max(xs),1),round(max(ys),1),'->',found,flush=True)
 if found: placed.append(found)
for x,y in placed:
 v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))); v.SetWidth(pcbnew.FromMM(0.5)); v.SetDrill(pcbnew.FromMM(0.3)); v.SetLayerPair(F,pcbnew.B_Cu); b.Add(v); v.SetNet(b.FindNet('GND'))
print('placed',len(placed))
b.BuildConnectivity(); f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones()); b.Save(P)
