import pcbnew
b=pcbnew.LoadBoard('/work/audit/_stage73_final.kicad_pcb');mm=pcbnew.ToMM
segs=[t for t in b.GetTracks() if t.GetNetname()=='I2C_SCL_CM0' and not isinstance(t,pcbnew.PCB_VIA)]
# print segments whose bbox in left x<30,y<60
for t in segs:
 s=t.GetStart();e=t.GetEnd(); x1,y1,x2,y2=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
 if min(x1,x2)<20 and min(y1,y2)<60:
  print(t.GetLayerName(),round(x1,2),round(y1,2),'->',round(x2,2),round(y2,2),round(mm(t.GetLength()),2))
print('--- vias')
for t in b.GetTracks():
 if t.GetNetname()=='I2C_SCL_CM0' and isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition(); print(round(mm(q.x),2),round(mm(q.y),2))
