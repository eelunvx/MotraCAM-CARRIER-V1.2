import pcbnew
P='/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb';b=pcbnew.LoadBoard(P);mm=pcbnew.ToMM
rem=[]
for t in list(b.GetTracks()):
 if isinstance(t,pcbnew.PCB_VIA): continue
 if t.GetNetname()!='3V3_SENSOR' or t.GetLayer()!=pcbnew.B_Cu: continue
 if mm(t.GetLength())>=0.6: continue
 bb=t.GetBoundingBox();bx0,by0=mm(bb.GetX()),mm(bb.GetY());bx1,by1=bx0+mm(bb.GetWidth()),by0+mm(bb.GetHeight())
 if bx0>=2.65 and bx1<=3.15 and by0>=26.30 and by1<=27.05:
  rem.append(t)
print('rem',len(rem))
for t in rem: print(' ',f'{mm(t.GetStart().x):.2f},{mm(t.GetStart().y):.2f}->{mm(t.GetEnd().x):.2f},{mm(t.GetEnd().y):.2f}'); b.Remove(t)
pcbnew.SaveBoard(P,b)
