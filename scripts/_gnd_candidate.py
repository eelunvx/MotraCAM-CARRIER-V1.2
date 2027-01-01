import pcbnew,math
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
# gather F GND zone fill
polys=[]
for z in b.Zones():
 if z.GetNetname()=='GND' and z.GetLayer()==pcbnew.F_Cu: polys.append(z.GetFilledPolysList(z.GetLayer()))
# obstacles other nets F/B tracks/vias and pads bbox approx
obs=[]
for t in b.GetTracks():
 if t.GetNetname()=='GND': continue
 if isinstance(t,pcbnew.PCB_VIA):
  p=t.GetPosition(); obs.append((mm(p.x),mm(p.y),mm(t.GetWidth())/2))
 else:
  s=t.GetStart(); e=t.GetEnd(); x1,y1,x2,y2=mm(s.x),mm(s.y),mm(e.x),mm(e.y); r=mm(t.GetWidth())/2
  n=max(1,int(math.hypot(x2-x1,y2-y1)/0.2)+1)
  for i in range(n+1): obs.append((x1+(x2-x1)*i/n,y1+(y2-y1)*i/n,r))
for fp in b.GetFootprints():
 for p in fp.Pads():
  if p.GetNetname()=='GND': continue
  bb=p.GetBoundingBox(); ax,ay,aw,ah=mm(bb.GetX()),mm(bb.GetY()),mm(bb.GetWidth()),mm(bb.GetHeight())
  # sample perimeter/area points
  for i in range(5):
   for j in range(5):
    px=ax+aw*i/4; py=ay+ah*j/4; obs.append((px,py,0.1))
cands=[]
for yi in range(581,637,3):
 for xi in range(563,628,3):
  x=xi/10; y=yi/10; pt=pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
  if not any(p.Contains(pt) for p in polys): continue
  dmin=min(math.hypot(x-ox,y-oy)-r for ox,oy,r in obs)
  cands.append((round(dmin,3),x,y))
cands.sort(reverse=True)
for c in cands[:15]: print(c)
