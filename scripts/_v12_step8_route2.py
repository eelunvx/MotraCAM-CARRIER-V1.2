import sys; sys.path.insert(0,'/work/scripts'); import pcbnew
from v12_router_lib import Router
from _v12_route_lib2 import route_net
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'; b=pcbnew.LoadBoard(P); r=Router(b,margin=0.26)
print('ILM_5V ->',route_net(b,r,'ILM_5V',0.15,prefer_layer=1))
b.Save(P)
