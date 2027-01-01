import sys; sys.path.insert(0,'/work/scripts')
import pcbnew, math, time
from v12_router_lib import Router, F, B, S
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'
b=pcbnew.LoadBoard(P); mm=pcbnew.ToMM
r=Router(b,margin=0.28)
def pads_of(net):
 out=[]
 for fp in b.GetFootprints():
  for p in fp.Pads():
   if p.GetNetname()==net: out.append((fp.GetReference(),p))
 return out
def fanout_via(ref,p,net,bbox,width=0.20,maxr=12):
 path=r.nearest_via_path(p,net,width=width,max_radius=maxr,bbox=bbox)
 if path is None: return False
 xy=[(mm(p.GetPosition().x),mm(p.GetPosition().y))]+[(x/S,y/S) for y,x in path]
 cc=r.compress(xy)
 for a,c in zip(cc,cc[1:]): r.add_track(net,F,a,c,width)
 vx,vy=path[-1][1]/S,path[-1][0]/S
 r.add_via(net,vx,vy); return True
# 5V_CM0 all pads via to In2 main zone (box y>=21.0)
n5c=b.FindNet('5V_CM0'); ok=0; fails=[]
for ref,p in pads_of('5V_CM0'):
 if fanout_via(ref,p,n5c,(0.6,21.0,89.4,79.4)): ok+=1
 else: fails.append(ref+'.'+p.GetNumber()); print('FAIL 5V_CM0',ref,p.GetNumber())
print('5V_CM0 fanout',ok,'fails',fails)
# 5V_BUCK top pads via to top zone
n5b=b.FindNet('5V_BUCK'); top=[]; bot=[]
for ref,p in pads_of('5V_BUCK'):
 (top if mm(p.GetPosition().y)<20.0 else bot).append((ref,p))
ok=0; fails=[]
for ref,p in top:
 if fanout_via(ref,p,n5b,(0.6,0.6,89.4,19.4)): ok+=1
 else: fails.append(ref); print('FAIL 5V_BUCK top',ref)
print('5V_BUCK top fanout',ok,'fails',fails)
# 5V_BUCK bottom pads: each independently via B to a top-zone via (no F snake around U3)
for ref,p in bot:
 for attempt in range(5):
  t0=time.time(); okv=r.route_to_via_box(n5b,p,(0.6,0.6,89.4,19.4),width=0.20,prefer_layer=1)
  print('5V_BUCK bottom',ref,'route_to_top_via',okv,round(time.time()-t0,2),flush=True)
  if okv: break
b.Save(P)
print('saved tracks',len(list(b.GetTracks())),'vias',sum(1 for x in b.GetTracks() if isinstance(x,pcbnew.PCB_VIA)))
