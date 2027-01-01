import pcbnew,os
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
net=os.environ['NET']; segs=[tuple(float(v) for v in s.split(',')) for s in os.environ['SEGS'].split(';')]
mm=pcbnew.ToMM; rm=[]
for t in b.GetTracks():
 if t.GetNetname()!=net or isinstance(t,pcbnew.PCB_VIA): continue
 s=t.GetStart();e=t.GetEnd();a=(mm(s.x),mm(s.y));c=(mm(e.x),mm(e.y))
 for x1,y1,x2,y2 in segs:
  if (abs(a[0]-x1)<0.02 and abs(a[1]-y1)<0.02 and abs(c[0]-x2)<0.02 and abs(c[1]-y2)<0.02) or (abs(a[0]-x2)<0.02 and abs(a[1]-y2)<0.02 and abs(c[0]-x1)<0.02 and abs(c[1]-y1)<0.02):
   rm.append(t);break
print('remove',len(rm),'of',net,flush=True)
for t in rm: b.Remove(t)
b.Save('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
