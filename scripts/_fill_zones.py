import pcbnew
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'
b=pcbnew.LoadBoard(P)
print('zones',len(list(b.Zones())))
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
print('filled')
b.Save(P)
print('saved')
