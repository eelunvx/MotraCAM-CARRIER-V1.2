import pcbnew
b=pcbnew.LoadBoard('/work/audit/_stage74_step1_clean.kicad_pcb');mm=pcbnew.ToMM
for net in ['CM0_RUN_PG','CM0_GLOBAL_EN']:
 print('###',net)
 for f in b.GetFootprints():
  for p in f.Pads():
   if p.GetNetname()==net:
    q=p.GetPosition(); print(' PAD',f.GetReference(),p.GetNumber(),round(mm(q.x),1),round(mm(q.y),1))
 for t in b.GetTracks():
  if t.GetNetname()!=net: continue
  if isinstance(t,pcbnew.PCB_VIA): q=t.GetPosition(); print(' VIA',round(mm(q.x),1),round(mm(q.y),1))
  else:
   s=t.GetStart();e=t.GetEnd();print(' ',t.GetLayerName(),round(mm(s.x),1),round(mm(s.y),1),'->',round(mm(e.x),1),round(mm(e.y),1))
