import pcbnew
v=pcbnew.PCB_VIA(pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'))
print([m for m in dir(v) if 'Drill' in m or 'Width' in m][:30])
