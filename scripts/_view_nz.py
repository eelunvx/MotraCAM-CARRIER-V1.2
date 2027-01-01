import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
for z in list(b.Zones()): b.Remove(z)
for fp in b.GetFootprints(): fp.SetReference(fp.GetReference())
b.Save('/work/audit/_view.kicad_pcb'); print('ok')
