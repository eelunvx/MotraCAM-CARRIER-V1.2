import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
print('In2_Cu',pcbnew.In2_Cu,'F',pcbnew.F_Cu,'B',pcbnew.B_Cu)
for t in b.GetTracks():
 if t.GetNetname()=='5V_BUCK' and not isinstance(t,pcbnew.PCB_VIA):
  if t.GetWidth()>pcbnew.FromMM(1.0):
   print('big',t.GetLayer(),t.GetLayerName(),mm(t.GetStart().x),mm(t.GetStart().y),'->',mm(t.GetEnd().x),mm(t.GetEnd().y),'w',mm(t.GetWidth()))
