import pcbnew
P='/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb';b=pcbnew.LoadBoard(P);mm=pcbnew.ToMM
def F(x,y): return pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
# move J1
j1=b.FindFootprintByReference('J1'); q=j1.GetPosition(); print('J1 old',mm(q.x),mm(q.y)); j1.SetPosition(F(3.95,17.8))
# helper endpoint match
def ep(t):
 if isinstance(t,pcbnew.PCB_VIA): return None
 s=t.GetStart();e=t.GetEnd();return (round(mm(s.x),2),round(mm(s.y),2),round(mm(e.x),2),round(mm(e.y),2))
def close(a,b,tol=0.03): return abs(a-b)<tol
rm=[]
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA): continue
 e=ep(t); net=t.GetNetname(); lay=t.GetLayer()
 if net=='CSI_D1_N' and any((close(e[0],3.04) and close(e[1],12.4)) or (close(e[2],3.04) and close(e[3],12.4)) for _ in [0]): rm.append(t)
 if net=='CSI_D1_P' and any((close(e[0],3.04) and close(e[1],13.4)) or (close(e[2],3.04) and close(e[3],13.4)) for _ in [0]): rm.append(t)
 if net=='CSI_D2_N' and any((close(e[0],3.04) and close(e[1],15.4)) or (close(e[2],3.04) and close(e[3],15.4)) for _ in [0]): rm.append(t)
 if net=='I2C_SDA_CM0': rm.append(t)
 if net=='3V3_SENSOR' and lay==pcbnew.F_Cu and max(e[0],e[2])<3.2 and 24<min(e[1],e[3])<26.2: rm.append(t)
 if net=='CSI_CK_P' and lay==pcbnew.F_Cu and max(e[0],e[2])<4.36 and max(e[1],e[3])<19.7: rm.append(t)
 if net=='CSI_CK_N' and lay==pcbnew.F_Cu and max(e[0],e[2])<7.95 and max(e[1],e[3])<19.6: rm.append(t)
 if net=='CSI_D2_P' and lay==pcbnew.F_Cu and max(e[0],e[2])<7.05 and max(e[1],e[3])<18.0: rm.append(t)
print('rm',len(rm))
for t in rm: b.Remove(t)
def add(net,x1,y1,x2,y2,w=0.15,layer=pcbnew.F_Cu):
 netd=None
 for n in b.GetNetInfo().NetsByNetcode().values():
  if n.GetNetname()==net: netd=n
 t=pcbnew.PCB_TRACK(b);t.SetStart(F(x1,y1));t.SetEnd(F(x2,y2));t.SetWidth(pcbnew.FromMM(w));t.SetLayer(layer);t.SetNet(netd);b.Add(t)
# new manual CSI start stubs and lane extensions (J1 moved up 0.6)
for net,py,lane in [('CSI_D1_N',12.4,0.65),('CSI_D1_P',13.4,1.00),('CSI_D2_N',15.4,1.35)]:
 ny=round(py-0.6,2)
 add(net,3.04,ny,lane,ny)
 add(net,lane,ny,lane,py)
pcbnew.SaveBoard(P,b);print('saved')
