import sys, pcbnew
b=pcbnew.LoadBoard(sys.argv[1]); mm=pcbnew.ToMM
for nm in sys.argv[2:]:
 print('###',nm)
 for t in b.GetTracks():
  if t.GetNetname()!=nm: continue
  if isinstance(t,pcbnew.PCB_VIA):
   p=t.GetPosition(); print(' VIA',round(mm(p.x),2),round(mm(p.y),2))
  else:
   s,e=t.GetStart(),t.GetEnd(); print(' ',t.GetLayerName(),f'({mm(s.x):.2f},{mm(s.y):.2f})->({mm(e.x):.2f},{mm(e.y):.2f})')
