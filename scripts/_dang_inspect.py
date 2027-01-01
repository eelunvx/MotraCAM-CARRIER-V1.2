import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
for net in ['CM0_RUN_PG','CSI_D2_P']:
 print('==',net)
 for t in b.GetTracks():
  if t.GetNetname()!=net: continue
  if isinstance(t,pcbnew.PCB_VIA):
   q=t.GetPosition();print(' VIA',round(mm(q.x),2),round(mm(q.y),2))
