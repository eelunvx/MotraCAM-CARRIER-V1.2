import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
cnt=0;tot=0
for t in b.GetTracks():
 if t.GetNetname()!='CM0_RUN_PG' or isinstance(t,pcbnew.PCB_VIA): continue
 if t.GetLayer()!=pcbnew.B_Cu: continue
 bb=t.GetBoundingBox();x0,y0=mm(bb.GetX()),mm(bb.GetY());x1,y1=x0+mm(bb.GetWidth()),y0+mm(bb.GetHeight())
 if x0>17 and x1<23.5 and y0>22 and y1<29.5:
  cnt+=1; tot+=mm(t.GetLength())
  if mm(t.GetLength())>0.3: print(f'{mm(t.GetStart().x):.2f},{mm(t.GetStart().y):.2f}->{mm(t.GetEnd().x):.2f},{mm(t.GetEnd().y):.2f}',round(mm(t.GetLength()),2))
print('cluster count',cnt,'len',tot)
