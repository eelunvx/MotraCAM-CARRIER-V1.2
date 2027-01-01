import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); mm=pcbnew.ToMM
for name in ['PG_5V','ILM_5V']:
 print('###',name)
 nc=b.FindNet(name).GetNetCode()
 for fp in b.GetFootprints():
  for p in fp.Pads():
   if p.GetNetCode()==nc:
    pos=p.GetPosition(); print(' pad',fp.GetReference(),p.GetNumber(),round(mm(pos.x),2),round(mm(pos.y),2))
 for t in b.GetTracks():
  if t.GetNetCode()!=nc: continue
  if isinstance(t,pcbnew.PCB_VIA):
   p=t.GetPosition(); print(' V',round(mm(p.x),2),round(mm(p.y),2),round(mm(t.GetWidth()),2))
  else:
   s=t.GetStart(); e=t.GetEnd();
   if max(mm(s.x),mm(e.x))<30: continue
   print(' ', 'F' if t.GetLayer()==pcbnew.F_Cu else 'B',round(mm(s.x),2),round(mm(s.y),2),'->',round(mm(e.x),2),round(mm(e.y),2),'w',round(mm(t.GetWidth()),2))
