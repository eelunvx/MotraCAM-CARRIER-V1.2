import pcbnew
from collections import defaultdict
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
nets=['3V3_SENSOR','I2C_SDA_CM0','I2C_SCL_CM0','CSI_CK_P','CSI_CK_N','CSI_D2_P','CSI_D2_N','CSI_D1_P','CSI_D1_N']
for net in nets:
 segs=[t for t in b.GetTracks() if t.GetNetname()==net and not isinstance(t,pcbnew.PCB_VIA)]
 vias=[t for t in b.GetTracks() if t.GetNetname()==net and isinstance(t,pcbnew.PCB_VIA)]
 print('\n###',net,'segs',len(segs),'vias',len(vias))
 for t in vias:
  q=t.GetPosition(); print(' VIA',round(mm(q.x),2),round(mm(q.y),2))
 # find endpoints with x between 8 and 30 (likely exits region)
 pts=[]
 for t in segs:
  for p in (t.GetStart(),t.GetEnd()):
   x,y=mm(p.x),mm(p.y)
   if 6<x<30 and 5<y<40: pts.append((round(x,1),round(y,1)))
 from collections import Counter
 print(' pts6-30:',Counter(pts).most_common(8))
 # pads of net
 for f in b.GetFootprints():
  for p in f.Pads():
   if p.GetNetname()==net:
    q=p.GetPosition(); print(' PAD',f.GetReference(),p.GetNumber(),round(mm(q.x),1),round(mm(q.y),1))
