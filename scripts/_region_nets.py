import pcbnew,sys,collections
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
x0,y0,x1,y1=map(float,sys.argv[1:5]); ign=set(sys.argv[5:])
d=collections.defaultdict(lambda:[0,999,999,-999,-999])
for t in b.GetTracks():
 if t.GetNetname() in ign: continue
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition(); x,y=mm(q.x),mm(q.y); lay='V'
  if x0<=x<=x1 and y0<=y<=y1:
   r=d[(t.GetNetname(),lay)]; r[0]+=1; r[1]=min(r[1],x);r[2]=min(r[2],y);r[3]=max(r[3],x);r[4]=max(r[4],y)
 else:
  s=t.GetStart();e=t.GetEnd(); xs,ys,xe,ye=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
  if max(xs,xe)>=x0 and min(xs,xe)<=x1 and max(ys,ye)>=y0 and min(ys,ye)<=y1:
   lay='F' if t.GetLayer()==pcbnew.F_Cu else 'B'
   r=d[(t.GetNetname(),lay)]; r[0]+=1; r[1]=min(r[1],xs,xe);r[2]=min(r[2],ys,ye);r[3]=max(r[3],xs,xe);r[4]=max(r[4],ys,ye)
for (n,l),r in sorted(d.items()): print(f"{n:18s} {l} n={r[0]:2d} bbox=({r[1]:.1f},{r[2]:.1f})-({r[3]:.1f},{r[4]:.1f})")
