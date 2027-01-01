import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); mm=pcbnew.ToMM
for name in ['USB_DP','USB_DN']:
 print('###',name)
 nc=b.FindNet(name).GetNetCode()
 for t in b.GetTracks():
  if t.GetNetCode()!=nc: continue
  if isinstance(t,pcbnew.PCB_VIA):
   p=t.GetPosition(); print('VIA',round(mm(p.x),3),round(mm(p.y),3),round(mm(t.GetWidth()),2))
  elif t.GetLayer()==pcbnew.F_Cu:
   s=t.GetStart(); e=t.GetEnd(); print('F',round(mm(s.x),3),round(mm(s.y),3),'->',round(mm(e.x),3),round(mm(e.y),3))
 # B.Cu segments outside bottom region y>66 or x outside 37..44
 segs=[t for t in b.GetTracks() if t.GetNetCode()==nc and not isinstance(t,pcbnew.PCB_VIA) and t.GetLayer()==pcbnew.B_Cu]
 out=[t for t in segs if not (min(mm(t.GetStart().x),mm(t.GetEnd().x))>36.5 and max(mm(t.GetStart().x),mm(t.GetEnd().x))<44 and min(mm(t.GetStart().y),mm(t.GetEnd().y))>66)]
 print('B total',len(segs),'outside',len(out))
 # print outside segments condensed (only those >0.4 length or endpoint non-tiny)
 for t in out:
  s=t.GetStart();e=t.GetEnd(); L=((mm(s.x)-mm(e.x))**2+(mm(s.y)-mm(e.y))**2)**0.5
  if L>0.3: print(' Bout %.2f'%L,round(mm(s.x),2),round(mm(s.y),2),'->',round(mm(e.x),2),round(mm(e.y),2))
