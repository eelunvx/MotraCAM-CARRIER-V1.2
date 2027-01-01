import pcbnew,os,math,collections
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
pts=[(float(a),float(c)) for a,c in [s.split(':') for s in os.environ['PTS'].split(',')]]
R=float(os.environ.get('R','3'))
def dist_seg(px,py,x1,y1,x2,y2):
 dx=x2-x1; dy=y2-y1
 if dx==dy==0: return math.hypot(px-x1,py-y1)
 t=max(0,min(1,((px-x1)*dx+(py-y1)*dy)/(dx*dx+dy*dy)))
 return math.hypot(px-(x1+t*dx),py-(y1+t*dy))
for px,py in pts:
 c=collections.Counter()
 for t in b.GetTracks():
  if isinstance(t,pcbnew.PCB_VIA): x=pcbnew.ToMM(t.GetPosition().x);y=pcbnew.ToMM(t.GetPosition().y);d=math.hypot(px-x,py-y)
  else:
   s=t.GetStart();e=t.GetEnd();d=dist_seg(px,py,pcbnew.ToMM(s.x),pcbnew.ToMM(s.y),pcbnew.ToMM(e.x),pcbnew.ToMM(e.y))
  if d<=R: c[t.GetNetname()]+=1
 print('PT',px,py,'R',R,dict(c.most_common(15)))
