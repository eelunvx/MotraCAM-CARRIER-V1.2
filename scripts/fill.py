import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones()); b.Save('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
