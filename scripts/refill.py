import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
f=pcbnew.ZONE_FILLER(b); zs=b.Zones(); print('zones',len(list(zs))); f.Fill(zs); pcbnew.SaveBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb',b); print('refilled')
