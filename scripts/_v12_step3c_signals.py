import sys, json, re, math; sys.path.insert(0,'/work/scripts')
import pcbnew, time
from v12_router_lib import Router
from _v12_route_lib2 import route_net, net_pads
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'
b=pcbnew.LoadBoard(P); mm=pcbnew.ToMM
# wide COMP nets first
rw=Router(b,margin=0.32)
for n in ['COMP_BUCK','COMP_RC']:
 print('WIDE',n,'W0.20 ->',route_net(b,rw,n,0.20,prefer_layer=0),flush=True)
b.Save(P)
b=pcbnew.LoadBoard(P); r=Router(b,margin=0.28)
d=json.load(open('/work/audit/drc_step3a.json')); un=set()
for u in d['unconnected_items']:
 n=re.search(r'\[([^\]]+)\]',u['items'][0]['description']).group(1); un.add(n)
un-={'COMP_BUCK','COMP_RC'}
def span(n):
 pads=[p for ref,p in net_pads(b,n)]
 if len(pads)<2: return 999
 # MST approx: sum nearest distances
 rem=set(range(len(pads))); cur=0; tot=0
 xs=[mm(p.GetPosition().x) for p in pads]; ys=[mm(p.GetPosition().y) for p in pads]
 rem.remove(0)
 while rem:
  j=min(rem,key=lambda k:(xs[k]-xs[cur])**2+(ys[k]-ys[cur])**2)
  tot+=math.hypot(xs[j]-xs[cur],ys[j]-ys[cur]); cur=j; rem.remove(j)
 return tot
order=sorted(un,key=lambda n:(span(n),n))
print('ORDER',[(n,round(span(n),1)) for n in order],flush=True)
fails=[]
for n in order:
 res=route_net(b,r,n,0.15,prefer_layer=1)
 print(n,'->',res,flush=True)
 if res[1]>0: fails.append((n,res[1]))
b.Save(P); print('FAILS',fails)
print('saved tracks',len(list(b.GetTracks())),'vias',sum(1 for x in b.GetTracks() if isinstance(x,pcbnew.PCB_VIA)))
