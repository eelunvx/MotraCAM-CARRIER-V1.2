import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); mm=pcbnew.ToMM
rem=0
for t in list(b.GetTracks()):
 if isinstance(t,pcbnew.PCB_VIA) or t.GetNetname()!='USB_DN' or t.GetLayer()!=pcbnew.B_Cu: continue
 s=t.GetStart();e=t.GetEnd();x1,y1,x2,y2=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
 if abs(x1-28.15)<0.02 and abs(x2-28.15)<0.02 and min(y1,y2)>=57.44 and max(y1,y2)<=62.46: b.Remove(t); rem+=1
print('removed',rem); b.Save('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
