import pcbnew,math
mm=pcbnew.ToMM
for lab,path in [('NEW','/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'),('OLD','/work/audit/_v12_opt5_before_local.kicad_pcb')]:
 b=pcbnew.LoadBoard(path);fs={f.GetReference():f for f in b.GetFootprints()}
 f=fs['R1']; print(lab,f.GetValue(),[(p.GetNetname(),round(mm(p.GetPosition().x),2),round(mm(p.GetPosition().y),2)) for p in f.Pads()])
 u1=fs['U1']; p2=[p for p in u1.Pads() if p.GetNumber()=='2'][0];p3=[p for p in u1.Pads() if p.GetNumber()=='3'][0]
 for p in f.Pads():
  if p.GetNetname() in ('20V_PROTECTED','EN_BUCK'):
   t=p2 if p.GetNetname()=='20V_PROTECTED' else p3
   print(p.GetNetname(),'->U1',t.GetNumber(),round(math.hypot(mm(p.GetPosition().x)-mm(t.GetPosition().x),mm(p.GetPosition().y)-mm(t.GetPosition().y)),2))
