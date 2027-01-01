import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
for net in ['CSI_CK_P','CSI_CK_N','CSI_D2_P','CSI_D2_N','CSI_D1_P']:
 print('\n'+net)
 arr=[]
 for t in b.GetTracks():
  if t.GetNetname()==net and not isinstance(t,pcbnew.PCB_VIA):
   if t.GetLayer()==pcbnew.F_Cu:
    s=t.GetStart();e=t.GetEnd(); arr.append((round(mm(s.x),2),round(mm(s.y),2),round(mm(e.x),2),round(mm(e.y),2),round(mm(t.GetLength()),1)))
 for a in arr[-12:]: print(' ',a)
