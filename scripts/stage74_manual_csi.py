import pcbnew
P='/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'
b=pcbnew.LoadBoard(P)
def F(x,y): return pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
def find_net(name):
 for n in b.GetNetInfo().NetsByNetcode().values():
  if n.GetNetname()==name: return n
 raise Exception('net '+name)
# 1) remove F vertical 3V3 x=2.05, y25.6..30.9
toremove=[]
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA): continue
 if t.GetNetname()=='3V3_SENSOR' and t.GetLayer()==pcbnew.F_Cu:
  s=t.GetStart();e=t.GetEnd();x1,y1,x2,y2=pcbnew.ToMM(s.x),pcbnew.ToMM(s.y),pcbnew.ToMM(e.x),pcbnew.ToMM(e.y)
  if abs(x1-2.05)<0.02 and abs(x2-2.05)<0.02 and abs(y1-25.6)<0.02 and abs(y2-30.9)<0.02:
   toremove.append(t)
print('remove',len(toremove))
for t in toremove: b.Remove(t)
# via at 2.05,25.6 net3V3
v=pcbnew.PCB_VIA(b); v.SetPosition(F(2.05,25.6)); v.SetWidth(pcbnew.FromMM(0.6)); v.SetDrill(pcbnew.FromMM(0.3)); v.SetNet(find_net('3V3_SENSOR')); b.Add(v)
def add_track(net,x1,y1,x2,y2,w=0.15,layer=pcbnew.F_Cu):
 t=pcbnew.PCB_TRACK(b); t.SetStart(F(x1,y1)); t.SetEnd(F(x2,y2)); t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(layer); t.SetNet(find_net(net)); b.Add(t)
# B 3V3 bridge via -> existing B copper 2.8,26.95
add_track('3V3_SENSOR',2.05,25.6,2.8,26.95,0.25,pcbnew.B_Cu)
# CSI manual lanes
routes={
 'CSI_D1_N':(12.4,0.65,29.75,4.3),
 'CSI_D1_P':(13.4,1.00,29.40,5.2),
 'CSI_D2_N':(15.4,1.35,29.05,6.1),
}
for net,(py,lane,yturn,vx) in routes.items():
 add_track(net,3.04,py,lane,py)
 add_track(net,lane,py,lane,yturn)
 add_track(net,lane,yturn,vx,yturn)
 add_track(net,vx,yturn,vx,30.0)
pcbnew.SaveBoard(P,b); print('saved')
