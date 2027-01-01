import pcbnew,sys
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
for net in ['20V_PROTECTED','IGND']:
 print('\n==',net,'PADS')
 for fp in b.GetFootprints():
  for p in fp.Pads():
   if p.GetNetname()==net:
    q=p.GetPosition();x,y=mm(q.x),mm(q.y)
    if x<16 and 8<y<40: print(fp.GetReference()+'.'+p.GetNumber(),round(x,2),round(y,2))
 print('TRACKS region')
 for t in b.GetTracks():
  if t.GetNetname()!=net: continue
  if isinstance(t,pcbnew.PCB_VIA):
   q=t.GetPosition();x,y=mm(q.x),mm(q.y)
   if x<12 and 14<y<34: print(' VIA',round(x,2),round(y,2),round(mm(t.GetWidth())/2,2))
  else:
   s=t.GetStart();e=t.GetEnd();x1,y1,x2,y2=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
   if min(x1,x2)<10 and max(y1,y2)>18 and min(y1,y2)<32 and max(x1,x2)>2:
    print(t.GetLayerName(),f'{x1:.2f},{y1:.2f}->{x2:.2f},{y2:.2f}',round(mm(t.GetLength()),2))
