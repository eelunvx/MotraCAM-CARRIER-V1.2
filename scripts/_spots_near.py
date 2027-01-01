import pcbnew,sys,math
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); mm=pcbnew.ToMM
x0,y0,x1,y1=map(float,sys.argv[1:5]); netarg=sys.argv[5]; r=float(sys.argv[6]) if len(sys.argv)>6 else 0.3; clr=float(sys.argv[7]) if len(sys.argv)>7 else 0.2
pads=[]; segs=[]
for f in b.GetFootprints():
 for p in f.Pads():
  if p.GetNetname()==netarg: continue
  bb=p.GetBoundingBox(); a,c=mm(bb.GetX()),mm(bb.GetY()); d=a+mm(bb.GetWidth()); e=c+mm(bb.GetHeight()); pads.append((a,c,d,e))
for t in b.GetTracks():
 if t.GetNetname()==netarg: continue
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition(); segs.append((mm(q.x),mm(q.y),mm(q.x),mm(q.y),mm(t.GetWidth())/2))
 else:
  s=t.GetStart();e=t.GetEnd(); segs.append((mm(s.x),mm(s.y),mm(e.x),mm(e.y),mm(t.GetWidth())/2))
def dseg(x,y,x1,y1,x2,y2):
 dx=x2-x1;dy=y2-y1;L2=dx*dx+dy*dy; tt=0 if L2==0 else max(0,min(1,((x-x1)*dx+(y-y1)*dy)/L2)); return math.hypot(x-(x1+tt*dx),y-(y1+tt*dy))
def ok(x,y):
 if x<r+clr+0.3 or y<r+clr+0.3 or x>80-r-clr-0.3 or y>80-r-clr-0.3: return False
 for a,c,d,e in pads:
  if math.hypot(max(a-x,0,x-d),max(c-y,0,y-e)) < r+clr: return False
 for x1,y1,x2,y2,rr in segs:
  if dseg(x,y,x1,y1,x2,y2) < r+rr+clr: return False
 return True
res=[]
for iy in range(int(round((y0)*10)),int(round(y1*10))+1):
 for ix in range(int(round(x0*10)),int(round(x1*10))+1):
  x=ix/10; y=iy/10
  if ok(x,y): res.append((x,y))
cx=float(sys.argv[8]) if len(sys.argv)>8 else x0; cy=float(sys.argv[9]) if len(sys.argv)>9 else y0; res.sort(key=lambda p:((p[0]-cx)**2+(p[1]-cy)**2))
print('count',len(res),'near',res[:20])
