import pcbnew,sys
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
x0,y0,x1,y1=map(float,sys.argv[1:5]); pts=[]
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition(); x,y=mm(q.x),mm(q.y)
  if x0<=x<=x1 and y0<=y<=y1: pts.append((x,y,mm(t.GetWidth())/2,t.GetNetname()))
# also THT pads
for f in b.GetFootprints():
 for p in f.Pads():
  if p.GetAttribute()==pcbnew.PAD_ATTRIB_PTH or p.IsOnLayer(pcbnew.In2_Cu):
   q=p.GetPosition(); x,y=mm(q.x),mm(q.y)
   if x0<=x<=x1 and y0<=y<=y1:
    bb=p.GetBoundingBox(); pts.append((x,y,max(mm(bb.GetWidth()),mm(bb.GetHeight()))/2,f.GetReference()+'.'+p.GetNumber()+':'+p.GetNetname()))
for x,y,r,n in sorted(pts,key=lambda a:(a[1],a[0])): print(f"{x:5.2f} {y:5.2f} r={r:.2f} {n}")
print('count',len(pts))
