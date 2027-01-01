import sys,json,re; sys.path.insert(0,'/work/scripts')
import pcbnew,time
from v12_router_lib import Router
from _v12_route_lib2 import route_net
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'
b=pcbnew.LoadBoard(P)
d=json.load(open('/work/audit/drc_step3b.json'))
nets=[]
for it in d['unconnected_items']:
 n=re.search(r'\[([^\]]+)\]',it['items'][0]['description']).group(1)
 if n not in nets: nets.append(n)
# delete all tracks/vias for these nets
rmnets=set(nets)
for t in list(b.GetTracks()):
 if t.GetNetname() in rmnets: b.Remove(t)
print('ripup nets',len(rmnets),flush=True)
r=Router(b,margin=0.28)
fails=[]
for n in nets:
 res=route_net(b,r,n,0.15,prefer_layer=1)
 print(n,'->',res,flush=True)
 if res[1]>0: fails.append((n,res[1]))
b.Save(P)
print('FAILS',fails)
