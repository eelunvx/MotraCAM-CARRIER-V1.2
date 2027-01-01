import sys; sys.path.insert(0,'/work/scripts'); import pcbnew
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'; b=pcbnew.LoadBoard(P); mm=pcbnew.ToMM
rem=[]
for t in b.GetTracks():
 if t.GetNetname() in ('EN_DBG','UART_MUX_SEL'): rem.append(t); continue
 if t.GetNetname()=='GND' and not isinstance(t,pcbnew.PCB_VIA) and t.GetLayer()==0:
  if abs(mm(t.GetStart().x)-74.78)<0.05 and abs(mm(t.GetStart().y)-37.57)<0.05 and abs(mm(t.GetEnd().x)-74.78)<0.05 and abs(mm(t.GetEnd().y)-38.7)<0.05: rem.append(t)
for t in rem: b.Remove(t)
b.Save(P); print('removed',len(rem))
