import sys; sys.path.insert(0,'/work/scripts'); import pcbnew,time
from v12_router_lib import Router,F,B,S
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'
b=pcbnew.LoadBoard(P); mm=pcbnew.ToMM; r=Router(b)
n5=b.FindNet('5V_BUCK')
pads={}
for fp in b.GetFootprints():
 for p in fp.Pads():
  if p.GetNetname()=='5V_BUCK': pads[fp.GetReference()]=p
print(list(pads))
order=['U3','R7','C7','R14']
# connect chain U3->R7, R7->C7, C7->R14 (or nearest)
connected=[pads['U3']]
for name in ['R7','C7','R14']:
 p2=pads[name]; ok=False
 for p1 in connected:
  t0=time.time(); ok=r.route_pair(n5,p1,p2,width=0.2)
  print('pair',p1.GetParentFootprint().GetReference(),name,ok,round(time.time()-t0,2))
  if ok: connected.append(p2); break
# route U3 to top zone via
t0=time.time(); okv=r.route_to_via_box(n5,pads['U3'],(0.6,0.6,89.4,19.4),width=0.2)
print('to top via',okv,round(time.time()-t0,2))
b.Save(P)
print('saved tracks',len(list(b.GetTracks())),'vias',sum(1 for x in b.GetTracks() if isinstance(x,pcbnew.PCB_VIA)))
