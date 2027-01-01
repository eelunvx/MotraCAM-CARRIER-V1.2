import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); mm=pcbnew.ToMM
for n in ['USB_VBUS','USB_CC1','USB_CC2']:
 nc=b.FindNet(n).GetNetCode(); print('###',n)
 for fp in b.GetFootprints():
  for p in fp.Pads():
   if p.GetNetCode()==nc: print(' PAD',fp.GetReference(),p.GetNumber(),round(mm(p.GetPosition().x),2),round(mm(p.GetPosition().y),2))
 c=0
 for t in b.GetTracks():
  if t.GetNetCode()==nc: c+=1
 print(' tracks',c)
