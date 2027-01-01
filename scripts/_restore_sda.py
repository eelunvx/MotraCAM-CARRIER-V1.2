import pcbnew
P='/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb';src=pcbnew.LoadBoard('/work/audit/_stage74_step1q_before_move.kicad_pcb');b=pcbnew.LoadBoard(P)
def sig(t):
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition();return ('V',round(pcbnew.ToMM(q.x),2),round(pcbnew.ToMM(q.y),2),t.GetNetname())
 s=t.GetStart();e=t.GetEnd();a=(round(pcbnew.ToMM(s.x),2),round(pcbnew.ToMM(s.y),2));c=(round(pcbnew.ToMM(e.x),2),round(pcbnew.ToMM(e.y),2));return ('T',)+tuple(sorted([a,c]))+(t.GetLayerName(),t.GetNetname())
have={sig(t) for t in b.GetTracks()}
add=[]
for t in src.GetTracks():
 if t.GetNetname()!='I2C_SDA_CM0': continue
 s=sig(t)
 if s not in have: add.append(t)
print('restore',len(add))
# clone tracks from src to b
net=None
for n in b.GetNetInfo().NetsByNetcode().values():
 if n.GetNetname()=='I2C_SDA_CM0': net=n
for t in add:
 if isinstance(t,pcbnew.PCB_VIA):
  v=pcbnew.PCB_VIA(b);v.SetPosition(t.GetPosition());v.SetWidth(t.GetWidth());v.SetDrill(t.GetDrill());v.SetNet(net);b.Add(v)
 else:
  nt=pcbnew.PCB_TRACK(b);nt.SetStart(t.GetStart());nt.SetEnd(t.GetEnd());nt.SetWidth(t.GetWidth());nt.SetLayer(t.GetLayer());nt.SetNet(net);b.Add(nt)
# remove our old-pad SDA segments
torem=[]
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA) or t.GetNetname()!='I2C_SDA_CM0': continue
 s=t.GetStart();e=t.GetEnd();x1,y1,x2,y2=pcbnew.ToMM(s.x),pcbnew.ToMM(s.y),pcbnew.ToMM(e.x),pcbnew.ToMM(e.y)
 pts={(round(x1,2),round(y1,2)),(round(x2,2),round(y2,2))}
 for pair in [((3.04,24.4),(3.5,24.6)),((3.5,24.6),(8.85,24.6)),((8.85,24.6),(8.85,27.35))]:
  if pts=={pair[0],pair[1]}: torem.append(t)
print('remove old route',len(torem))
for t in torem: b.Remove(t)
pcbnew.SaveBoard(P,b);print('saved')
