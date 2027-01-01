import sys; sys.path.insert(0,'/work/scripts')
import pcbnew, math, time
from v12_router_lib import Router, F, B, S, NX, NY
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'
b=pcbnew.LoadBoard(P); mm=pcbnew.ToMM
# --- add planes ---
def add_zone(netname, layer, pts, name):
 z=pcbnew.ZONE(b); z.SetNet(b.FindNet(netname)); z.SetLayer(layer); z.SetIsRuleArea(False)
 z.SetZoneName(name); z.SetLocalClearance(pcbnew.FromMM(0.2)); z.SetMinThickness(pcbnew.FromMM(0.2))
 z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
 try: z.SetThermalReliefGap(pcbnew.FromMM(0.25)); z.SetThermalReliefSpokeWidth(pcbnew.FromMM(0.3))
 except Exception as e: print('thermal',e)
 z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
 poly=pcbnew.SHAPE_POLY_SET(); poly.NewOutline()
 for x,y in pts: poly.Append(pcbnew.FromMM(x),pcbnew.FromMM(y))
 z.SetOutline(poly); b.Add(z); return z
#add_zone('GND',pcbnew.In1_Cu,[(0.3,0.3),(89.7,0.3),(89.7,79.7),(0.3,79.7)],'GND_plane_In1')
#add_zone('5V_BUCK',pcbnew.In2_Cu,[(0.3,0.3),(89.7,0.3),(89.7,20.0),(0.3,20.0)],'5V_BUCK_plane_In2_top')
#add_zone('5V_CM0',pcbnew.In2_Cu,[(0.3,20.5),(89.7,20.5),(89.7,79.7),(0.3,79.7)],'5V_CM0_plane_In2_main')
print('zones added',len(list(b.Zones())))
# --- GND fanout ---
r=Router(b); gnd=b.FindNet('GND'); nc=gnd.GetNetCode()
smd=[]; pth=0
for fp in b.GetFootprints():
 for p in fp.Pads():
  if p.GetNetname()!='GND': continue
  if p.GetAttribute()==pcbnew.PAD_ATTRIB_PTH: pth+=1; continue
  if p.GetAttribute()==pcbnew.PAD_ATTRIB_NPTH: continue
  smd.append((fp.GetReference(),p))
print('GND pads smd',len(smd),'pth',pth)
ok=0; fails=[]
t0=time.time()
for ref,p in smd:
 path=r.nearest_via_path(p,gnd,width=0.25,max_radius=6.0)
 if path is None:
  fails.append((ref,p.GetNumber())); print('FAIL',ref,p.GetNumber(),round(mm(p.GetPosition().x),2),round(mm(p.GetPosition().y),2)); continue
 xy=[(mm(p.GetPosition().x),mm(p.GetPosition().y))]+[(x/S,y/S) for y,x in path]
 cc=r.compress(xy)
 for a,c in zip(cc,cc[1:]): r.add_track(gnd,F,a,c,0.25)
 vx,vy=path[-1][1]/S,path[-1][0]/S
 r.add_via(gnd,vx,vy)
 ok+=1
 if ok%20==0: print('fanout',ok,'/',len(smd),'t',round(time.time()-t0,1),flush=True)
print('GND fanout ok',ok,'fails',len(fails),fails[:20])
# fill and save
b.Save(P)
print('saved tracks',len(list(b.GetTracks())),'vias',sum(1 for x in b.GetTracks() if isinstance(x,pcbnew.PCB_VIA)))
