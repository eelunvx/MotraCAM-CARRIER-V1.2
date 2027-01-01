import pcbnew,collections,math
b=pcbnew.LoadBoard('/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb');mm=pcbnew.ToMM
nets=collections.defaultdict(list); fps=list(b.GetFootprints())
for f in fps:
 for p in f.Pads():
  n=p.GetNetname()
  if n: nets[n].append((f.GetReference(),p.GetNumber(),round(mm(p.GetPosition().x),2),round(mm(p.GetPosition().y),2),p.GetAttribute()))
print('footprints',len(fps),'pads',sum(len(list(f.Pads())) for f in fps),'nets',len(nets))
for n,v in sorted(nets.items(), key=lambda kv:(-len(kv[1]),kv[0])):
 print(f'{n:<28} {len(v):3d} '+' '.join(f'{r}.{p}' for r,p,*_ in v[:12]))
