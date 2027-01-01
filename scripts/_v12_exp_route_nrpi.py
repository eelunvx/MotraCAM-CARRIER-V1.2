import sys; sys.path.insert(0,'/work/scripts'); import pcbnew
from v12_router_lib import Router
from _v12_route_lib2 import route_net
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'
for m,pl in [(0.28,1),(0.24,1),(0.24,0)]:
 b=pcbnew.LoadBoard(P); r=Router(b,margin=m)
 res=route_net(b,r,'CM0_nRPIBOOT',0.15,prefer_layer=pl)
 print('nRPIBOOT',m,pl,res)
 if res[1]==0: b.Save(P); break
