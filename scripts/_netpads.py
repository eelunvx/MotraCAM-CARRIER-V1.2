import pcbnew,sys
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
for net in ['I2C_SCL_CM0','I2C_SDA_CM0','3V3_SENSOR','CM0_RUN_PG','CM0_GLOBAL_EN']:
 print('\n',net)
 for fp in b.GetFootprints():
  for p in fp.Pads():
   if p.GetNetname()==net:
    q=p.GetPosition(); print(' ',fp.GetReference()+'.'+p.GetNumber(),round(mm(q.x),1),round(mm(q.y),1))
