import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); mm=pcbnew.ToMM
fp=b.FindFootprintByReference('J2')
for num in ['A4','B9','A5','A6','A7','A8','A9','B4','B5','B6','B7','B8','A1','B12','A12','B1','S1']:
 p=fp.FindPadByNumber(num)
 if not p: continue
 bb=p.GetBoundingBox(); x0,y0,x1,y1=mm(bb.GetX()),mm(bb.GetY()),mm(bb.GetX()+bb.GetWidth()),mm(bb.GetY()+bb.GetHeight())
 print(num,p.GetNetname(),'pos',round(mm(p.GetPosition().x),2),round(mm(p.GetPosition().y),2),'bbox',round(x0,2),round(y0,2),round(x1,2),round(y1,2),'sz',round(mm(p.GetSize().x),2),round(mm(p.GetSize().y),2))
print('--- nearby tracks F.Cu y68-73 x35-45')
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA):
  p=t.GetPosition(); x,y=mm(p.x),mm(p.y)
  if 35<=x<=45 and 68<=y<=73: print('V',t.GetNetname(),round(x,2),round(y,2))
 else:
  if t.GetLayer()!=pcbnew.F_Cu: continue
  s=t.GetStart(); e=t.GetEnd(); sx,sy,ex,ey=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
  if max(sx,ex)>=35 and min(sx,ex)<=45 and max(sy,ey)>=68 and min(sy,ey)<=73 and ((sx-ex)**2+(sy-ey)**2)**0.5>0.15:
   print('F',t.GetNetname(),round(sx,2),round(sy,2),'->',round(ex,2),round(ey,2),'w',round(mm(t.GetWidth()),2))
