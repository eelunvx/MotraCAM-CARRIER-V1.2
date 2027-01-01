import pcbnew,math
b=pcbnew.LoadBoard('/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb');mm=pcbnew.ToMM
fs={f.GetReference():f for f in b.GetFootprints()}
for r in ['U1','U3']:
 f=fs[r]; print('\n=='+r, f.GetValue(), round(mm(f.GetPosition().x),2),round(mm(f.GetPosition().y),2), '==')
 for p in f.Pads():
  print(' pad',p.GetNumber(),p.GetNetname(),round(mm(p.GetPosition().x),2),round(mm(p.GetPosition().y),2),'size',round(mm(p.GetSize().x),2),round(mm(p.GetSize().y),2))
print('\n== U1/U3 peripheral and nearby parts ==')
for r in ['C3','C4','C5','C6','C8','R1','R2','R3','R4','R5','R6','R7','R8','R14','R15','R16','R17','R18','R19','C9','C11','C15','C17','C7','TP2','TP3','TP7']:
 f=fs[r]; bb=f.GetBoundingBox(False,False)
 print(r, f.GetValue(), round(mm(f.GetPosition().x),2),round(mm(f.GetPosition().y),2), 'bbox',round(mm(bb.GetLeft()),2),round(mm(bb.GetTop()),2),round(mm(bb.GetRight()),2),round(mm(bb.GetBottom()),2))
print('\n== all footprints in x=35..82,y=0..35 ==')
for f in b.GetFootprints():
 x,y=mm(f.GetPosition().x),mm(f.GetPosition().y)
 if 35<=x<=82 and 0<=y<=35:
  bb=f.GetBoundingBox(False,False)
  print(f.GetReference(),f.GetValue()[:20],round(x,2),round(y,2),'bbox',round(mm(bb.GetLeft()),2),round(mm(bb.GetTop()),2),round(mm(bb.GetRight()),2),round(mm(bb.GetBottom()),2))
