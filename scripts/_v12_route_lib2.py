import sys; sys.path.insert(0,'/work/scripts')
import pcbnew, math, time
from v12_router_lib import F,B,S
def net_pads(b,netname):
 out=[]
 for fp in b.GetFootprints():
  for p in fp.Pads():
   if p.GetNetname()==netname: out.append((fp.GetReference(),p))
 return out
def route_net(b,r,netname,width,prefer_layer=1,max_pairs_try=400):
 net=b.FindNet(netname); pads=[p for ref,p in net_pads(b,netname)]
 if len(pads)<2: return (0,0,0)
 mm=pcbnew.ToMM
 used={id(p):0 for p in pads}
 connected=[pads[0]]; todo=pads[1:]; okcnt=0; failcnt=0
 t0=time.time()
 while todo:
  prog=False
  # candidate pairs sorted by distance + usage penalty
  cand=[]
  for i,a in enumerate(connected):
   ax,ay=mm(a.GetPosition().x),mm(a.GetPosition().y)
   for j,c in enumerate(todo):
    cx,cy=mm(c.GetPosition().x),mm(c.GetPosition().y)
    d=math.hypot(ax-cx,ay-cy)+used[id(a)]*8.0
    cand.append((d,i,j))
  cand.sort()
  tried=0
  for d,i,j in cand:
   if tried>=max_pairs_try: break
   tried+=1
   a=connected[i]; c=todo[j]
   if r.route_pair(net,a,c,width=width,prefer_layer=prefer_layer):
    connected.append(c); used[id(a)]+=1; used[id(c)]+=1; todo.pop(j); okcnt+=1; prog=True; break
  if not prog:
   break
 return (okcnt,len(todo),round(time.time()-t0,1))
