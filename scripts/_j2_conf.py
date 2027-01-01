import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); mm=pcbnew.ToMM
def dump(name,x0,x1,y0,y1):
 print('\n###',name)
 nc=b.FindNet(name).GetNetCode()
 for fp in b.GetFootprints():
  for p in fp.Pads():
   if p.GetNetCode()==nc:
    pos=p.GetPosition(); x,y=mm(pos.x),mm(pos.y)
    if x0<=x<=x1 and y0<=y<=y1: print(' PAD',fp.GetReference(),p.GetNumber(),round(x,2),round(y,2))
 for t in b.GetTracks():
  if t.GetNetCode()!=nc: continue
  if isinstance(t,pcbnew.PCB_VIA):
   p=t.GetPosition(); x,y=mm(p.x),mm(p.y)
   if x0<=x<=x1 and y0<=y<=y1: print(' V',round(x,2),round(y,2),round(mm(t.GetWidth()),2))
  else:
   s=t.GetStart(); e=t.GetEnd(); sx,sy,ex,ey=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
   L=((sx-ex)**2+(sy-ey)**2)**0.5
   # print if bbox overlaps region and length >0.15 or layer F
   if max(sx,ex)>=x0 and min(sx,ex)<=x1 and max(sy,ey)>=y0 and min(sy,ey)<=y1:
    if L>0.15 or t.GetLayer()==pcbnew.F_Cu:
     print(' ', 'F' if t.GetLayer()==pcbnew.F_Cu else 'B',round(sx,2),round(sy,2),'->',round(ex,2),round(ey,2),'L%.2f'%L,'w',round(mm(t.GetWidth()),2))
dump('3V3_MCU',42,47,67,75)
dump('OVLO_5V',33,37,70,75)
dump('CM0_3V3',38,46,70,76)
dump('STROBE_SENSOR',33,47,73,79)
