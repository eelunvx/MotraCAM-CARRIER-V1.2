import pcbnew,math,heapq
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); mm=pcbnew.ToMM
start=(29.59,75.6); goal=(28.76,74.8); W=0.15; CLR=0.2
# obstacles nonGND on F/B? via/through all; tracks on F.Cu; pads on F.Cu
pads=[];segs=[];vias=[]
for fp in b.GetFootprints():
 for p in fp.Pads():
  if p.GetNetname()=='GND' or not p.IsOnLayer(pcbnew.F_Cu): continue
  bb=p.GetBoundingBox(); pads.append((mm(bb.GetX()),mm(bb.GetY()),mm(bb.GetX()+bb.GetWidth()),mm(bb.GetY()+bb.GetHeight())))
for t in b.GetTracks():
 if t.GetNetname()=='GND': continue
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition(); vias.append((mm(q.x),mm(q.y),mm(t.GetWidth())/2))
 elif t.GetLayer()==pcbnew.F_Cu:
  s=t.GetStart(); e=t.GetEnd(); segs.append((mm(s.x),mm(s.y),mm(e.x),mm(e.y),mm(t.GetWidth())/2))
def sd(px,py,x1,y1,x2,y2):
 dx=x2-x1;dy=y2-y1;L=dx*dx+dy*dy
 if L==0:return math.hypot(px-x1,py-y1)
 t=max(0,min(1,((px-x1)*dx+(py-y1)*dy)/L));return math.hypot(px-(x1+t*dx),py-(y1+t*dy))
def rd(px,py,x0,y0,x1,y1):
 dx=max(x0-px,0,px-x1);dy=max(y0-py,0,py-y1);return math.hypot(dx,dy)
def ok(x,y):
 r=W/2+CLR
 if x<0.5 or x>79.5 or y<0.5 or y>79.5: return False
 for x0,y0,x1,y1 in pads:
  if x0-r<=x<=x1+r and y0-r<=y<=y1+r and rd(x,y,x0,y0,x1,y1)<r: return False
 for x1,y1,x2,y2,tr in segs:
  if min(x1,x2)-1<=x<=max(x1,x2)+1 and min(y1,y2)-1<=y<=max(y1,y2)+1 and sd(x,y,x1,y1,x2,y2)<tr+r: return False
 for vx,vy,vr in vias:
  if abs(x-vx)<1 and abs(y-vy)<1 and math.hypot(x-vx,y-vy)<vr+r: return False
 return True
G=0.1
# allow goal itself regardless; start ok?
print('start ok',ok(*start))
def snap(p):
 return (round(p[0]/G)*G,round(p[1]/G)*G)
s=snap(start); g=snap(goal); print(s,g,ok(*g))
# goal snap may collide with other? via same net; allow cells within .25 of goal
def okgoal(x,y):
 if math.hypot(x-goal[0],y-goal[1])<=0.25: return True
 return ok(x,y)
openq=[(math.hypot(s[0]-g[0],s[1]-g[1]),0,s)]; prev={s:None}; gs={s:0}; 
# limit region x20..40 y70..79.5
while openq:
 f,c,p=heapq.heappop(openq)
 if c!=gs.get(p): continue
 if p==g: break
 if abs(p[0]-goal[0])<0.25 and abs(p[1]-goal[1])<0.25 and okgoal(*p):
  prev[g]=p; gs[g]=c+math.hypot(p[0]-goal[0],p[1]-goal[1]); break
 for dx,dy in ((G,0),(-G,0),(0,G),(0,-G),(G,G),(G,-G),(-G,G),(-G,-G)):
  q=(round((p[0]+dx)/G)*G,round((p[1]+dy)/G)*G)
  if not (20<=q[0]<=40 and 70<=q[1]<=79.5): continue
  if q==g: pass
  elif not okgoal(*q): continue
  nc=c+math.hypot(q[0]-p[0],q[1]-p[1]); 
  if nc<gs.get(q,1e9): gs[q]=nc; prev[q]=p; heapq.heappush(openq,(nc+math.hypot(q[0]-g[0],q[1]-g[1]),nc,q))
if g not in prev: print('no path'); raise SystemExit
path=[]; q=g
while q: path.append(q); q=prev[q]
path=path[::-1]; print('path nodes',len(path),'len',round(gs[g],2))
# simplify collinear
simp=[path[0]]
for i in range(1,len(path)-1):
 if (path[i][0]-simp[-1][0])*(path[i+1][1]-path[i][1]) != (path[i][1]-simp[-1][1])*(path[i+1][0]-path[i][0]): simp.append(path[i])
simp.append(path[-1])
# add track segments
for a,c in zip(simp,simp[1:]):
 t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(int(round(a[0]*1e6)),int(round(a[1]*1e6)))); t.SetEnd(pcbnew.VECTOR2I(int(round(c[0]*1e6)),int(round(c[1]*1e6)))); t.SetWidth(int(W*1e6)); t.SetLayer(pcbnew.F_Cu); t.SetNet(b.FindNet('GND')); b.Add(t)
pcbnew.SaveBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb',b); print('added',len(simp)-1,'segs')
