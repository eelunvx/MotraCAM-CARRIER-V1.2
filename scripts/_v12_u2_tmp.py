import pcbnew
b=pcbnew.LoadBoard('/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb');mm=pcbnew.ToMM
f=[x for x in b.GetFootprints() if x.GetReference()=='U2'][0]
for p in f.Pads():
 print(p.GetNumber(),p.GetNetname(),round(mm(p.GetPosition().x),2),round(mm(p.GetPosition().y),2),round(mm(p.GetSize().x),2),round(mm(p.GetSize().y),2))
print('around below U2:')
for g in b.GetFootprints():
 x,y=mm(g.GetPosition().x),mm(g.GetPosition().y)
 if 52<x<72 and 42<y<52: print(g.GetReference(),g.GetValue(),round(x,2),round(y,2))
