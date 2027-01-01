import pcbnew
b=pcbnew.LoadBoard('/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'); mm=pcbnew.ToMM
def inbox(x,y,x0,y0,x1,y1): return x0<=x<=x1 and y0<=y<=y1
x0,y0,x1,y1=48,0,73,18
print('FOOTPRINTS in region:')
for fp in b.GetFootprints():
 bb=fp.GetBoundingBox(); l,t,r,bt=mm(bb.GetLeft()),mm(bb.GetTop()),mm(bb.GetRight()),mm(bb.GetBottom())
 if r>=x0 and l<=x1 and bt>=y0 and t<=y1:
  print(' FP',fp.GetReference(),fp.GetValue(),'pos',round(mm(fp.GetPosition().x),2),round(mm(fp.GetPosition().y),2),'rot',fp.GetOrientationDegrees(),'bbox',round(l,2),round(t,2),round(r,2),round(bt,2))
print('\nTRACKS/VIAS in region:')
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA):
  p=t.GetPosition(); x,y=mm(p.x),mm(p.y)
  if inbox(x,y,x0,y0,x1,y1): print(' VIA',t.GetNetname(),round(x,2),round(y,2),'d0.6')
 else:
  s,e=t.GetStart(),t.GetEnd(); sx,sy,ex,ey=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
  if (inbox(sx,sy,x0,y0,x1,y1) or inbox(ex,ey,x0,y0,x1,y1)):
   print(' TRK','F' if t.GetLayer()==0 else 'B',t.GetNetname(),f'({sx:.2f},{sy:.2f})->({ex:.2f},{ey:.2f})','w',round(mm(t.GetWidth()),2))
print('\nPADS in region (non-unconnected):')
for fp in b.GetFootprints():
 for p in fp.Pads():
  bb=p.GetBoundingBox(); l,t,r,bt=mm(bb.GetLeft()),mm(bb.GetTop()),mm(bb.GetRight()),mm(bb.GetBottom())
  if r>=x0 and l<=x1 and bt>=y0 and t<=y1 and not p.GetNetname().startswith('unconnected-'):
   q=p.GetPosition(); print(' PAD',fp.GetReference(),p.GetNumber(),p.GetNetname(),round(mm(q.x),2),round(mm(q.y),2),'bbox',round(l,2),round(t,2),round(r,2),round(bt,2),'lay',p.GetLayerName())
