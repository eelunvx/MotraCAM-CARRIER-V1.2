import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); mm=pcbnew.ToMM
# list F.Cu tracks (non-J2 old net?) intersecting box x36..45 y68..75
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA): continue
 if t.GetLayer()!=pcbnew.F_Cu: continue
 bb=t.GetBoundingBox(); x0,y0,x1,y1=mm(bb.GetX()),mm(bb.GetY()),mm(bb.GetX()+bb.GetWidth()),mm(bb.GetY()+bb.GetHeight())
 if x1<36 or x0>45 or y1<68 or y0>75: continue
 s=t.GetStart();e=t.GetEnd()
 print('F',t.GetNetname(),round(mm(s.x),2),round(mm(s.y),2),'->',round(mm(e.x),2),round(mm(e.y),2),'w',round(mm(t.GetWidth()),2))
print('--- vias in box')
for t in b.GetTracks():
 if not isinstance(t,pcbnew.PCB_VIA): continue
 p=t.GetPosition(); x,y=mm(p.x),mm(p.y)
 if 36<=x<=45 and 68<=y<=75:
  print('V',t.GetNetname(),round(x,2),round(y,2),round(mm(t.GetWidth()),2))
print('--- all pads in box')
for fp in b.GetFootprints():
 if fp.GetReference()=='J2': continue
 for p in fp.Pads():
  pos=p.GetPosition(); x,y=mm(pos.x),mm(pos.y)
  if 36<=x<=45 and 68<=y<=75:
   bb=p.GetBoundingBox(); print('PAD',fp.GetReference(),p.GetNumber(),p.GetNetname(),round(x,2),round(y,2),'bbox',round(mm(bb.GetX()),2),round(mm(bb.GetY()),2),round(mm(bb.GetX()+bb.GetWidth()),2),round(mm(bb.GetY()+bb.GetHeight()),2))
