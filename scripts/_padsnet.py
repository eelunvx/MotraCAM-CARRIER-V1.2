import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
for net in ['SHUTTER_SENSOR','ILM_5V','LED_A']:
 print('\n',net)
 for fp in b.GetFootprints():
  for p in fp.Pads():
   if p.GetNetname()==net:
    q=p.GetPosition();print(' ',fp.GetReference()+'.'+p.GetNumber(),round(mm(q.x),2),round(mm(q.y),2))
