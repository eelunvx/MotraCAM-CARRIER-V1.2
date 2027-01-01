import sys; sys.path.insert(0,'/work/scripts'); import pcbnew, time
from v12_router_lib import Router
from _v12_route_lib2 import route_net
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'
b=pcbnew.LoadBoard(P); r=Router(b,margin=0.28)
t=time.time(); print('PG m0.28 ->',route_net(b,r,'PG_5V',0.15,prefer_layer=None),'sec',round(time.time()-t,1)); b.Save(P)
