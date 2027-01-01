import pcbnew, math
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); mm=pcbnew.ToMM
fp=b.FindFootprintByReference('J2')
fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(40.0),pcbnew.FromMM(75.85)))
fp.SetOrientationDegrees(0)
print('fp',mm(fp.GetPosition().x),mm(fp.GetPosition().y),fp.GetOrientationDegrees())
for p in fp.Pads():
 pos=p.GetPosition(); bb=p.GetBoundingBox(); print(repr(p.GetNumber()),p.GetNetname(),'pos',round(mm(pos.x),3),round(mm(pos.y),3),'bbox',round(mm(bb.GetX()),3),round(mm(bb.GetY()),3),round(mm(bb.GetX()+bb.GetWidth()),3),round(mm(bb.GetY()+bb.GetHeight()),3),'attr',p.GetAttribute(),'drill',round(mm(p.GetDrillSize().x),2),round(mm(p.GetDrillSize().y),2))
# nearest same-net track/via excluding J2 pads' own old? old tracks still positions
for netname in ['USB_CC1','USB_CC2','USB_DP','USB_DN','CHASSIS_GND']:
 print('--',netname)
 nc=b.FindNet(netname).GetNetCode()
 for p in fp.Pads():
  if p.GetNetCode()!=nc: continue
  px=mm(p.GetPosition().x); py=mm(p.GetPosition().y)
  best=(99,None)
  for t in b.GetTracks():
   if t.GetNetCode()!=nc: continue
   if isinstance(t,pcbnew.PCB_VIA):
    q=t.GetPosition(); d=math.hypot(mm(q.x)-px,mm(q.y)-py); desc='VIA %.2f,%.2f'%(mm(q.x),mm(q.y))
   else:
    s=t.GetStart(); e=t.GetEnd(); sx,sy,ex,ey=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
    # dist point to segment
    dx=ex-sx; dy=ey-sy; L2=dx*dx+dy*dy
    tt=0 if L2==0 else max(0,min(1,((px-sx)*dx+(py-sy)*dy)/L2)); qx=sx+tt*dx; qy=sy+tt*dy; d=math.hypot(px-qx,py-qy); desc='SEG L%d w%.2f %.2f,%.2f->%.2f,%.2f'%(t.GetLayer(),mm(t.GetWidth()),sx,sy,ex,ey)
   if d<best[0]: best=(d,desc)
  print(' pad',p.GetNumber(),'at',round(px,2),round(py,2),'nearest',round(best[0],2),best[1])
