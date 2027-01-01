import pcbnew
P='/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb';b=pcbnew.LoadBoard(P);mm=pcbnew.ToMM
rem=[]
for t in list(b.GetTracks()):
 if isinstance(t,pcbnew.PCB_VIA): continue
 n=t.GetNetname();s=t.GetStart();e=t.GetEnd();x1,y1,x2,y2=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
 bb=t.GetBoundingBox(); bx0,by0=mm(bb.GetX()),mm(bb.GetY());bx1,by1=bx0+mm(bb.GetWidth()),by0+mm(bb.GetHeight())
 if n=='3V3_SENSOR' and t.GetLayer()==pcbnew.B_Cu and bx0>=2.80 and bx1<=3.10 and by0>=26.30 and by1<=27.0 and mm(t.GetLength())<0.6:
  rem.append(t)
 elif n=='CM0_GLOBAL_EN' and t.GetLayer()==pcbnew.F_Cu and bx0>=15.4 and bx1<=16.65 and by0>=18.4 and by1<=19.6:
  rem.append(t)
print('rem',len(rem)); 
for t in rem: print(' ',t.GetNetname(),t.GetLayerName(),round(mm(t.GetLength()),2)); b.Remove(t)
pcbnew.SaveBoard(P,b)
