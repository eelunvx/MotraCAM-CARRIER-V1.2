import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
for t in b.GetTracks():
 if t.GetNetname() in ('CSI_D1_N','CSI_D1_P','CSI_D2_N'):
  if isinstance(t,pcbnew.PCB_VIA):
   q=t.GetPosition();print(t.GetNetname(),round(mm(q.x),2),round(mm(q.y),2),'w',round(mm(t.GetWidth()),2),'d',round(mm(t.GetDrillValue()),2))
  elif t.GetLayer()==pcbnew.F_Cu and mm(t.GetLength())>0.2:
   # print widths of horizontal bottom
   s=t.GetStart();e=t.GetEnd()
   if mm(s.y)>28 or mm(e.y)>28: print(t.GetNetname(),'trkw',round(mm(t.GetWidth()),2))
