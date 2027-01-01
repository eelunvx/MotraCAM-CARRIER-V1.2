import sys,time; sys.path.insert(0,'/work/scripts')
import pcbnew
from v12_router_lib import Router,F,B,S,NX,NY
from _v12_route_lib2 import route_net
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'; b=pcbnew.LoadBoard(P); mm=pcbnew.ToMM
r=Router(b,margin=0.28)
for n in ['SHUTTER_MCU','EN_DBG']:
 print(n,'->',route_net(b,r,n,0.15,prefer_layer=1),flush=True)
# connect U14.4 3V3_MCU stub (0.15 mm) to existing 3V3_MCU via at (69.5,30.8)
net=b.FindNet('3V3_MCU'); nc=net.GetNetCode(); aF,aB,aV=r.allow_masks(nc)
p=[q for q in b.FindFootprintByReference('U14').Pads() if q.GetNumber()=='4'][0]
src=r.cells_for_pad(p,aF,aB)
vias=[t for t in b.GetTracks() if isinstance(t,pcbnew.PCB_VIA) and t.GetNetname()=='3V3_MCU']
target=None
for v in vias:
 vx,vy=mm(v.GetPosition().x),mm(v.GetPosition().y)
 if abs(vx-69.5)<0.1 and abs(vy-30.8)<0.1: target=(vx,vy)
print('target via',target,'src',len(src),flush=True)
if target:
 tx,ty=target; found=False
 for dx in [0,0.1,-0.1,0.2,-0.2]:
  for dy in [0,0.1,-0.1,0.2,-0.2]:
   gy=int(round((ty+dy)*S)); gx=int(round((tx+dx)*S))
   if not (0<=gy<NY and 0<=gx<NX and aF[gy,gx]): continue
   path=r.astar(nc,src,[(0,gy,gx)],aF,aB,aV,prefer_layer=0)
   if path is not None:
    r.commit_path(net,path,p,p,width=0.15,start_layer=path[0][0],end_layer=path[-1][0]); found=True
    print('U14.4 routed to via via offset',dx,dy,'len',len(path)); break
  if found: break
 print('U14.4 routed?',found)
# manual ILM_5V F.Cu
net=b.FindNet('ILM_5V'); F=pcbnew.F_Cu
pts=[(58.75,27.80),(58.55,27.50),(57.45,27.50),(57.45,29.23),(56.35,29.23)]
for a,c in zip(pts,pts[1:]): r.add_track(net,F,a,c,0.15)
print('ILM manual added')
b.Save(P)
