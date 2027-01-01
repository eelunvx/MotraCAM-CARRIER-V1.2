import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); mm=pcbnew.ToMM
for name in ['LED_A','SHUTTER_SENSOR','ILM_5V','PG_5V','OVLO_5V']:
 print('\n###',name)
 nc=b.FindNet(name).GetNetCode()
 for fp in b.GetFootprints():
  for p in fp.Pads():
   if p.GetNetCode()==nc:
    pos=p.GetPosition(); print(' PAD',fp.GetReference(),p.GetNumber(),round(mm(pos.x),2),round(mm(pos.y),2))
 segs=[t for t in b.GetTracks() if t.GetNetCode()==nc]
 print(' items',len(segs))
 for t in segs:
  if isinstance(t,pcbnew.PCB_VIA):
   p=t.GetPosition(); print(' V',round(mm(p.x),3),round(mm(p.y),3),round(mm(t.GetWidth()),2))
  else:
   s=t.GetStart();e=t.GetEnd();
   if t.GetLayer()==pcbnew.F_Cu:
    print(' F',round(mm(s.x),3),round(mm(s.y),3),'->',round(mm(e.x),3),round(mm(e.y),3),'w',round(mm(t.GetWidth()),2))
 # B.Cu summary
 bsegs=[t for t in segs if not isinstance(t,pcbnew.PCB_VIA) and t.GetLayer()==pcbnew.B_Cu]
 print(' B segs',len(bsegs),'vias total',sum(isinstance(t,pcbnew.PCB_VIA) for t in segs))
 if bsegs:
  print(' B bbox',min(mm(t.GetStart().x) for t in bsegs),max(mm(t.GetStart().x) for t in bsegs))
