import pcbnew,math,os
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
zf=[z for z in b.Zones() if z.GetZoneName()=='GND_plane_F'][0];zi=[z for z in b.Zones() if z.GetZoneName()=='GND_plane'][0]
pf=zf.GetFilledPolysList(pcbnew.F_Cu);pi=zi.GetFilledPolysList(pcbnew.In1_Cu)
g=b.FindNet('GND')
gvias=[(mm(t.GetPosition().x),mm(t.GetPosition().y)) for t in b.GetTracks() if isinstance(t,pcbnew.PCB_VIA) and t.GetNetname()=='GND']
no_via=[i for i in range(pf.OutlineCount()) if not any(pf.COutline(i).PointInside(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))) for x,y in gvias)]
print('outlines',pf.OutlineCount(),'no_via',len(no_via),flush=True)
CELL=2.0;buckets={}
def add(ob):
 bb=ob.GetBoundingBox()
 for cx in range(int(math.floor(mm(bb.GetX())/CELL)),int(math.floor(mm(bb.GetRight())/CELL))+1):
  for cy in range(int(math.floor(mm(bb.GetY())/CELL)),int(math.floor(mm(bb.GetBottom())/CELL))+1): buckets.setdefault((cx,cy),[]).append(ob)
for fp in b.GetFootprints():
 for pad in fp.Pads(): add(pad)
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA): add(t)
 elif t.GetNetname()!='GND': add(t)
def clear(pt,rad):
 cx=int(math.floor(mm(pt.x)/CELL));cy=int(math.floor(mm(pt.y)/CELL))
 for ix in range(cx-1,cx+2):
  for iy in range(cy-1,cy+2):
   for ob in buckets.get((ix,iy),[]):
    r=0.25 if ob.GetClass()=='PAD' and ob.GetNetname()=='GND' else (0.30 if ob.GetClass()=='PCB_VIA' and ob.GetNetname()=='GND' else rad)
    if ob.HitTest(pt,pcbnew.FromMM(r)): return False
 return True
def inside(poly,pt,o,rad):
 if not (poly.Contains(pt) and o.PointInside(pt)): return False
 for a in range(8):
  q=pcbnew.VECTOR2I(pt.x+pcbnew.FromMM(rad*math.cos(a*math.pi/4)),pt.y+pcbnew.FromMM(rad*math.sin(a*math.pi/4)))
  if not (poly.Contains(q) and o.PointInside(q)): return False
 return True
found=[]
for i in no_via:
 o=pf.COutline(i);bb=o.BBox();f=None
 x0=max(0.5,mm(bb.GetX()));x1=min(79.5,mm(bb.GetRight()));y0=max(0.5,mm(bb.GetY()));y1=min(79.5,mm(bb.GetBottom()))
 x=x0
 while x<=x1 and not f:
  y=y0
  while y<=y1:
   pt=pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
   if pf.Contains(pt) and o.PointInside(pt) and inside(pf,pt,o,0.27) and pi.Contains(pt) and clear(pt,0.45): f=(round(x,2),round(y,2));break
   y+=0.1
  x+=0.1
 if f:
  found.append((i,f));x,y=f
  v=pcbnew.PCB_VIA(b);v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y)));v.SetWidth(pcbnew.FromMM(0.5));v.SetDrill(pcbnew.FromMM(0.3));v.SetNet(g);v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu);v.SetViaType(pcbnew.VIATYPE_THROUGH);b.Add(v)
print('found/added',len(found),found,flush=True)
if found:
 pcbnew.ZONE_FILLER(b).Fill(b.Zones());b.Save('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
