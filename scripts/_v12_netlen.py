import pcbnew, math
b=pcbnew.LoadBoard('/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'); mm=pcbnew.ToMM
for nm in ['CSI_D2_P','CSI_D2_N','CSI_CK_P','CSI_CK_N','CSI_D1_P','CSI_D1_N','USB_DP','USB_DN','SW_BUCK']:
 L={}; nv=0; segs={}
 for t in b.GetTracks():
  if t.GetNetname()!=nm: continue
  if isinstance(t,pcbnew.PCB_VIA): nv+=1; continue
  l=t.GetLayer(); L[t.GetLayerName()]=L.get(t.GetLayerName(),0)+math.hypot(mm(t.GetEnd().x-t.GetStart().x),mm(t.GetEnd().y-t.GetStart().y)); segs[t.GetLayerName()]=segs.get(t.GetLayerName(),0)+1
 print(nm,'total',round(sum(L.values()),2),L,'vias',nv,'segs',segs)
