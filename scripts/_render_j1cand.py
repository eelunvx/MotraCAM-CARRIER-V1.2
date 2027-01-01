import pcbnew
b=pcbnew.LoadBoard('/work/audit/_stage74_j1_candidate.kicad_pcb')
for t in list(b.GetTracks()): b.Remove(t)
for z in list(b.Zones()): b.Remove(z)
pcbnew.SaveBoard('/work/audit/_j1cand_render.kicad_pcb',b)
