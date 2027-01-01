import pcbnew
b=pcbnew.LoadBoard('/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'); mm=pcbnew.ToMM
L={0:'F.Cu',31:'B.Cu'}
nets=['SW_BUCK','CSI_D2_P','CSI_D2_N','CSI_CK_P','CSI_CK_N','CSI_D1_P','CSI_D1_N','USB_DP','USB_DN','PORT_VCC_RAW','PORT_VCC_FUSED','20V_IR','20V_PROTECTED','5V_BUCK','5V_CM0','COMP_BUCK','COMP_RC','FB_5V']
for nm in nets:
 print('\n###',nm)
 tr=[t for t in b.GetTracks() if t.GetNetname()==nm]
 for t in tr:
  if isinstance(t,pcbnew.PCB_VIA):
   p=t.GetPosition(); print(' VIA',round(mm(p.x),2),round(mm(p.y),2),'d',round(mm(t.GetWidth()),2),'drill',round(mm(t.GetDrillValue()),2))
  else:
   s=t.GetStart(); e=t.GetEnd(); print(' TRK',L.get(t.GetLayer(),t.GetLayer()),round(mm(s.x),2),round(mm(s.y),2),'->',round(mm(e.x),2),round(mm(e.y),2),'w',round(mm(t.GetWidth()),2),'len',round(((mm(e.x)-mm(s.x))**2+(mm(e.y)-mm(s.y))**2)**.5,2))
print('\n### key pads')
for fp in b.GetFootprints():
 if fp.GetReference() in ['U1','L1','D3','U3','R19','C9','U14','J3','J4','J5','J6','J1','J2']:
  print('FP',fp.GetReference(),fp.GetValue(),round(mm(fp.GetPosition().x),2),round(mm(fp.GetPosition().y),2),fp.GetOrientationDegrees())
  for p in fp.Pads():
   q=p.GetPosition(); bb=p.GetBoundingBox(); print('  pad',p.GetNumber(),p.GetNetname(),round(mm(q.x),2),round(mm(q.y),2),'bbox',round(mm(bb.GetLeft()),2),round(mm(bb.GetTop()),2),round(mm(bb.GetRight()),2),round(mm(bb.GetBottom()),2))
