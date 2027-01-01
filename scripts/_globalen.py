import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
for fp in b.GetFootprints():
 for p in fp.Pads():
  if p.GetNetname()=='CM0_GLOBAL_EN':
   q=p.GetPosition();print('PAD',fp.GetReference()+'.'+p.GetNumber(),round(mm(q.x),2),round(mm(q.y),2))
for t in b.GetTracks():
 if t.GetNetname()!='CM0_GLOBAL_EN': continue
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition();print('VIA',round(mm(q.x),2),round(mm(q.y),2))
