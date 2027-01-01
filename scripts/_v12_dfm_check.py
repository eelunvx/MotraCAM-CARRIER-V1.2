import pcbnew,math,json
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'; b=pcbnew.LoadBoard(P); mm=pcbnew.ToMM
# board edge bbox
xs=[];ys=[]
for d in b.GetDrawings():
 if d.GetLayer()==pcbnew.Edge_Cuts:
  bb=d.GetBoundingBox(); xs+= [mm(bb.GetLeft()),mm(bb.GetRight())]; ys+=[mm(bb.GetTop()),mm(bb.GetBottom())]
x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys); print('edge bbox',round(x0,2),round(y0,2),round(x1,2),round(y1,2))
edge=[]
for f in b.GetFootprints():
 for p in f.Pads():
  bb=p.GetBoundingBox(); l,t,r,bo=[mm(v) for v in (bb.GetLeft(),bb.GetTop(),bb.GetRight(),bb.GetBottom())]
  dist=min(l-x0,x1-r,t-y0,y1-bo)
  edge.append((dist,f.GetReference()+'.'+p.GetNumber(),'pad',p.GetNetname(),round(l,2),round(t,2),round(r,2),round(bo,2)))
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA):
  x,y=mm(t.GetPosition().x),mm(t.GetPosition().y); rad=mm(t.GetWidth(pcbnew.F_Cu))/2
  dist=min(x-rad-x0,x1-x-rad,y-rad-y0,y1-y-rad); edge.append((dist,'VIA','via',t.GetNetname(),round(x-rad,2),round(y-rad,2),round(x+rad,2),round(y+rad,2)))
 else:
  s,e=t.GetStart(),t.GetEnd(); w=mm(t.GetWidth())/2
  l=min(mm(s.x),mm(e.x))-w; r=max(mm(s.x),mm(e.x))+w; tp=min(mm(s.y),mm(e.y))-w; bo=max(mm(s.y),mm(e.y))+w
  dist=min(l-x0,x1-r,tp-y0,y1-bo); edge.append((dist,'TRACK','track',t.GetNetname(),round(l,2),round(tp,2),round(r,2),round(bo,2)))
edge.sort(); print('\nClosest copper to edge:')
for e in edge[:12]: print(round(e[0],3),e[1],e[2],e[3],e[4:])
# drills/annular
vias=[]; th=[]
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA):
  d=mm(t.GetDrillValue()); size=mm(t.GetWidth(pcbnew.F_Cu)); vias.append((d,size,(size-d)/2))
print('\nvias n',len(vias),'drill set',sorted(set(round(v[0],3) for v in vias)),'min annular',min(round(v[2],3) for v in vias),'min size',min(round(v[1],3) for v in vias))
for f in b.GetFootprints():
 for p in f.Pads():
  if p.GetDrillSize().x>0:
   th.append((round(mm(p.GetDrillSize().x),3),round(mm(p.GetDrillSize().y),3),round(mm(p.GetSize().x),3),round(mm(p.GetSize().y),3),f.GetReference()+'.'+p.GetNumber(),p.GetNetname()))
print('plated/through pads',len(th),'min round drill',min(t[0] for t in th),'sample small',sorted(set((t[0],t[1]) for t in th))[:12])
# same-footprint adjacent pad gaps (solder mask bridge proxy)
gaps=[]
for f in b.GetFootprints():
 ps=[]
 for p in f.Pads():
  if p.GetAttribute()==pcbnew.PAD_ATTRIB_SMD:
   bb=p.GetBoundingBox(); ps.append((mm(bb.GetLeft()),mm(bb.GetTop()),mm(bb.GetRight()),mm(bb.GetBottom()),p.GetNumber()))
 for i in range(len(ps)):
  for j in range(i+1,len(ps)):
   a=ps[i]; c=ps[j]
   dx=max(a[0]-c[2],c[0]-a[2]); dy=max(a[1]-c[3],c[1]-a[3])
   if dx<0 and dy<0: continue
   gap=math.hypot(max(dx,0),max(dy,0))
   if gap<0.35: gaps.append((round(gap,3),f.GetReference(),a[4],c[4]))
gaps.sort(); print('\ntightest same-footprint SMD gaps (<0.35mm):')
for g in gaps[:20]: print(g)
