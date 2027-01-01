import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
f=b.FindFootprintByReference('J1')
for p in f.Pads():
 q=p.GetPosition(); x,y=mm(q.x),mm(q.y); n=p.GetNetname()
 # nearest same net copper track/via
 best=999; desc=''
 for t in b.GetTracks():
  if t.GetNetname()!=n: continue
  if isinstance(t,pcbnew.PCB_VIA): q2=t.GetPosition(); pts=[q2]
  else: pts=[t.GetStart(),t.GetEnd()]
  for q2 in pts:
   d=((mm(q2.x)-x)**2+(mm(q2.y)-y)**2)**0.5
   if d<best: best=d; desc=str((round(mm(q2.x),1),round(mm(q2.y),1),t.GetLayerName()))
 print(p.GetNumber(),n,round(x,2),round(y,2),'nearest',round(best,2),desc)
# connectivity unconnected
b.BuildConnectivity(); conn=b.GetConnectivity(); print('unconn',conn.GetUnconnectedCount(False))
