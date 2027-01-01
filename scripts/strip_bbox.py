import pcbnew,os
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
net=os.environ['NET']; x0,y0,x1,y1=[float(v) for v in os.environ['BBOX'].split(',')]
rm=[]
for t in b.GetTracks():
 if t.GetNetname()!=net: continue
 if isinstance(t,pcbnew.PCB_VIA):
  x=pcbnew.ToMM(t.GetPosition().x); y=pcbnew.ToMM(t.GetPosition().y)
  if x0<=x<=x1 and y0<=y<=y1: rm.append(t)
 else:
  bb=t.GetBoundingBox(); a=pcbnew.ToMM(bb.GetX()); c=a+pcbnew.ToMM(bb.GetWidth()); e=pcbnew.ToMM(bb.GetY()); f=e+pcbnew.ToMM(bb.GetHeight())
  if c>=x0 and a<=x1 and f>=y0 and e<=y1: rm.append(t)
print('remove',len(rm),'of',net,flush=True)
for t in rm: b.Remove(t)
b.Save('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
