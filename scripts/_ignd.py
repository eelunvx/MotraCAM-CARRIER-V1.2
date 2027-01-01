import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
for t in b.GetTracks():
 if t.GetNetname()!='IGND': continue
 if isinstance(t,pcbnew.PCB_VIA): q=t.GetPosition(); print('VIA',round(mm(q.x),2),round(mm(q.y),2))
 else:
  s=t.GetStart();e=t.GetEnd();print(t.GetLayerName(),round(mm(s.x),2),round(mm(s.y),2),'->',round(mm(e.x),2),round(mm(e.y),2),'w',round(mm(t.GetWidth()),2))
