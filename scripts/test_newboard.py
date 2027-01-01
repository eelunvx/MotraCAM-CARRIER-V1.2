import pcbnew
b=pcbnew.NewBoard('/work/audit/test_new.kicad_pcb')
print('board',b, 'layers', b.GetCopperLayerCount())
b.Save('/work/audit/test_new.kicad_pcb')
