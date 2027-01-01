import pcbnew,math
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
net='3V3_SENSOR'
trs=[t for t in b.GetTracks() if t.GetNetname()==net]
key=lambda x,y:(round(x,3),round(y,3))
def ends(t):
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition();p=key(mm(q.x),mm(q.y));return [p,p]
 s=t.GetStart();e=t.GetEnd();return [key(mm(s.x),mm(s.y)),key(mm(e.x),mm(e.y))]
adj={}
for i,t in enumerate(trs):
 for p in ends(t): adj.setdefault(p,[]).append(i)
start=None
for i,t in enumerate(trs):
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition()
  if abs(mm(q.x)-5.65)<0.02 and abs(mm(q.y)-13.2)<0.02: start=i
print('start',start)
seen={start}; stack=[start]
while stack:
 i=stack.pop()
 for p in ends(trs[i]):
  for j in adj[p]:
   if j not in seen: seen.add(j);stack.append(j)
xs=[];ys=[]
for i in seen:
 for x,y in ends(trs[i]): xs.append(x);ys.append(y)
print('comp tracks',len(seen),'bbox',min(xs),min(ys),max(xs),max(ys))
# pads near component?
touch=[]
for fp in b.GetFootprints():
 for pad in fp.Pads():
  if pad.GetNetname()!=net: continue
  q=pad.GetPosition();x,y=mm(q.x),mm(q.y)
  if min(xs)-1<=x<=max(xs)+1 and min(ys)-1<=y<=max(ys)+1:
   # distance to any endpoint
   if any(math.hypot(x-a,y-c)<0.8 for a,c in zip(xs,ys)): touch.append(fp.GetReference()+'.'+pad.GetNumber())
print('touch pads',touch)
if not touch and max(ys)<28:
 rm=[trs[i] for i in seen]
 for t in rm: b.Remove(t)
 pcbnew.SaveBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb',b);print('removed',len(rm))
else: print('NOT removed')
