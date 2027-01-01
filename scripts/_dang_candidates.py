import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
targets=[('3V3_SENSOR',0.708),('3V3_SENSOR',0.55),('CM0_GLOBAL_EN',0.1),('CM0_RUN_PG',7.35),('CSI_CK_N',2.25),('CSI_D2_P',0)]
for t in b.GetTracks():
 L=round(mm(t.GetLength()),3)
 if isinstance(t,pcbnew.PCB_VIA):
  if t.GetNetname()=='CSI_D2_P':
   q=t.GetPosition(); print('VIA',t.GetNetname(),round(mm(q.x),2),round(mm(q.y),2))
  continue
 n=t.GetNetname()
 for tn,tl in targets:
  if n==tn and (tl==0 or abs(L-tl)<0.05):
   s=t.GetStart();e=t.GetEnd()
   print(n,t.GetLayerName(),L,f'{mm(s.x):.2f},{mm(s.y):.2f}->{mm(e.x):.2f},{mm(e.y):.2f}')
