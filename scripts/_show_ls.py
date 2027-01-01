import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); mm=pcbnew.ToMM
for net in ['LED_A','SHUTTER_SENSOR']:
 print('###',net)
 for t in b.GetTracks():
  if t.GetNetname()!=net: continue
  if isinstance(t,pcbnew.PCB_VIA):
   p=t.GetPosition(); x,y=mm(p.x),mm(p.y)
   if 26<=x<=47 and 66<=y<=80: print(' V',round(x,2),round(y,2))
  else:
   s=t.GetStart(); e=t.GetEnd(); sx,sy,ex,ey=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
   L=((sx-ex)**2+(sy-ey)**2)**0.5
   if max(sx,ex)>=26 and min(sx,ex)<=47 and max(sy,ey)>=66 and min(sy,ey)<=80 and L>0.25:
    print(' ','F' if t.GetLayer()==pcbnew.F_Cu else 'B',round(sx,2),round(sy,2),'->',round(ex,2),round(ey,2),'L',round(L,1),'w',round(mm(t.GetWidth()),2))
