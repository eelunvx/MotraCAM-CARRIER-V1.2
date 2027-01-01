import pcbnew,math
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); mm=pcbnew.ToMM
cx,cy=29.59,75.6
res=[]
for t in b.GetTracks():
 if t.GetNetname()!='GND': continue
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition(); x,y=mm(q.x),mm(q.y); res.append((math.hypot(x-cx,y-cy),'via',round(x,2),round(y,2)))
 else:
  s=t.GetStart(); e=t.GetEnd(); sx,sy,ex,ey=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
  d=min(math.hypot(sx-cx,sy-cy),math.hypot(ex-cx,ey-cy))
  res.append((d,'trk','F' if t.GetLayer()==0 else 'B',round(sx,2),round(sy,2),round(ex,2),round(ey,2)))
for fp in b.GetFootprints():
 for p in fp.Pads():
  if p.GetNetname()=='GND':
   q=p.GetPosition(); x,y=mm(q.x),mm(q.y); res.append((math.hypot(x-cx,y-cy),'pad',fp.GetReference(),p.GetNumber(),round(x,2),round(y,2)))
for r in sorted(res)[:15]: print(r)
