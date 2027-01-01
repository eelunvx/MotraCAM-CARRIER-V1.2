import pcbnew, json
b=pcbnew.LoadBoard('/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'); mm=pcbnew.ToMM
x0,y0,x1,y1=48,0,73,18
out={'pads':[],'tracks':[],'vias':[],'fps':[]}
for fp in b.GetFootprints():
 bb=fp.GetBoundingBox(); l,t,r,bt=mm(bb.GetLeft()),mm(bb.GetTop()),mm(bb.GetRight()),mm(bb.GetBottom())
 if r>=x0 and l<=x1 and bt>=y0 and t<=y1:
  out['fps'].append([fp.GetReference(),round(mm(fp.GetPosition().x),2),round(mm(fp.GetPosition().y),2)])
 for p in fp.Pads():
  bb=p.GetBoundingBox(); l,t,r,bt=mm(bb.GetLeft()),mm(bb.GetTop()),mm(bb.GetRight()),mm(bb.GetBottom())
  if r>=x0 and l<=x1 and bt>=y0 and t<=y1 and not p.GetNetname().startswith('unconnected-'):
   out['pads'].append([fp.GetReference(),p.GetNumber(),p.GetNetname(),round(l,2),round(t,2),round(r,2),round(bt,2),p.GetLayerName()])
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA):
  p=t.GetPosition(); x,y=mm(p.x),mm(p.y)
  if x0<=x<=x1 and y0<=y<=y1: out['vias'].append([t.GetNetname(),round(x,2),round(y,2)])
 else:
  s,e=t.GetStart(),t.GetEnd(); sx,sy,ex,ey=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
  if (x0<=sx<=x1 and y0<=sy<=y1) or (x0<=ex<=x1 and y0<=ey<=y1):
   out['tracks'].append([t.GetNetname(),t.GetLayer(),round(sx,2),round(sy,2),round(ex,2),round(ey,2),round(mm(t.GetWidth()),2)])
json.dump(out,open('/work/audit/_region_top.json','w'))
print('ok')
