import pcbnew
p='/usr/share/kicad/footprints/Connector_FFC-FPC.pretty'
fp=pcbnew.FootprintLoad(p,'Molex_200528-0150_1x15-1MP_P1.00mm_Horizontal')
print('pads')
for pad in fp.Pads():
 q=pad.GetPosition(); print(pad.GetNumber(),round(pcbnew.ToMM(q.x),2),round(pcbnew.ToMM(q.y),2),'size',round(pcbnew.ToMM(pad.GetSize().x),2),round(pcbnew.ToMM(pad.GetSize().y),2),'attr',pad.GetAttribute())
bb=fp.GetBoundingBox(); print('bbox',round(pcbnew.ToMM(bb.GetX()),2),round(pcbnew.ToMM(bb.GetY()),2),round(pcbnew.ToMM(bb.GetX()+bb.GetWidth()),2),round(pcbnew.ToMM(bb.GetY()+bb.GetHeight()),2))
# fab lines extents
xs=[];ys=[]
for g in fp.GraphicalItems():
 if g.GetLayer()==pcbnew.F_Fab and g.GetClass()=='MGRAPHIC' or g.GetLayer()==pcbnew.F_Fab and 'PCB_SHAPE' in g.GetClass():
  pass
for g in fp.GraphicalItems():
 try:
  if g.GetLayer()==pcbnew.F_Fab:
   bb=g.GetBoundingBox(); xs+= [pcbnew.ToMM(bb.GetX()),pcbnew.ToMM(bb.GetX()+bb.GetWidth())]; ys+=[pcbnew.ToMM(bb.GetY()),pcbnew.ToMM(bb.GetY()+bb.GetHeight())]
 except: pass
print('fab bbox',min(xs),min(ys),max(xs),max(ys))
