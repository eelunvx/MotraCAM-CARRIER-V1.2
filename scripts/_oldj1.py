import pcbnew,math
b=pcbnew.LoadBoard('/work/audit/_stage73_final.kicad_pcb');mm=pcbnew.ToMM
fp=b.FindFootprintByReference('J1')
for p in fp.Pads():
 q=p.GetPosition(); x,y=mm(q.x),mm(q.y)
 if p.GetNetname() in ('I2C_SCL_CM0','I2C_SDA_CM0','3V3_SENSOR','CSI_CK_P'):
  print('PAD',p.GetNumber(),p.GetNetname(),round(x,2),round(y,2))
  for t in b.GetTracks():
   if t.GetNetname()!=p.GetNetname(): continue
   s=t.GetStart();e=t.GetEnd()
   for q2 in (s,e):
    d=math.hypot(mm(q2.x)-x,mm(q2.y)-y)
    if d<1.0: print(' ',t.GetLayerName(),round(mm(s.x),2),round(mm(s.y),2),'->',round(mm(e.x),2),round(mm(e.y),2))
