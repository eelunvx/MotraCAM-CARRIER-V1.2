import pcbnew,sys,math
path=sys.argv[1] if len(sys.argv)>1 else '/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'
b=pcbnew.LoadBoard(path);mm=pcbnew.ToMM
zones={}
for z in b.Zones():
 if z.GetNetname()=='GND': zones[z.GetLayer()]=z
# polygons per layer
polys=[]
for L,z in zones.items():
 poly=z.GetFilledPolysList(L)
 for i in range(poly.OutlineCount()):
  o=poly.Outline(i);pp=[(mm(o.CPoint(k).x),mm(o.CPoint(k).y)) for k in range(o.PointCount())]
  xs=[p[0] for p in pp];ys=[p[1] for p in pp]
  polys.append({'id':len(polys),'L':L,'i':i,'bbox':(min(xs),min(ys),max(xs),max(ys)),'poly':poly,'parent':len(polys)})
def find(a):
 while polys[a]['parent']!=a:
  polys[a]['parent']=polys[polys[a]['parent']]['parent'];a=polys[a]['parent']
 return a
def union(a,c):
 a=find(a);c=find(c)
 if a!=c: polys[c]['parent']=a
def contains(p,x,y):
 x0,y0,x1,y1=p['bbox']
 if not (x0-.05<=x<=x1+.05 and y0-.05<=y<=y1+.05): return False
 return p['poly'].Contains(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y)))
# through points on GND
pts=[]
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA) and t.GetNetname()=='GND':
  q=t.GetPosition();pts.append((mm(q.x),mm(q.y),'via'))
for fp in b.GetFootprints():
 for p in fp.Pads():
  if p.GetNetname()!='GND' or p.GetAttribute() not in (pcbnew.PAD_ATTRIB_PTH,pcbnew.PAD_ATTRIB_NPTH): continue
  q=p.GetPosition();pts.append((mm(q.x),mm(q.y),fp.GetReference()+'.'+p.GetNumber()))
for x,y,nm in pts:
 hits=[p['id'] for p in polys if contains(p,x,y)]
 for a in hits[1:]: union(hits[0],a)
# components; main = contains largest In1 polygon
comps={}
for p in polys: comps.setdefault(find(p['id']),[]).append(p)
print(path,'polys',len(polys),'components',len(comps))
for r,ps in comps.items():
 layers=sorted(set(p['L'] for p in ps));area=sum((p['bbox'][2]-p['bbox'][0])*(p['bbox'][3]-p['bbox'][1]) for p in ps)
 print(' comp layers',layers,'n',len(ps),'areasum',round(area,2),'bboxes',[tuple(round(v,2) for v in p['bbox']) for p in ps[:4]])
