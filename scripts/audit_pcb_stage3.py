import pcbnew,json
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
tracks=[t for t in b.GetTracks() if not isinstance(t,pcbnew.PCB_VIA)]
vias=[t for t in b.GetTracks() if isinstance(t,pcbnew.PCB_VIA)]
length=sum(pcbnew.ToMM(t.GetLength()) for t in tracks)
nets=sorted({t.GetNetname() for t in b.GetTracks() if t.GetNetname()})
json.dump({'tracks':len(tracks),'vias':len(vias),'track_length_mm':round(length,2),'routed_nets':nets,'netclass_count':len(json.load(open('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pro'))['net_settings']['classes'])},open('/work/audit/pcb-routing-stage1-metrics.json','w'),indent=2,ensure_ascii=False)
print('tracks',len(tracks),'vias',len(vias),'len',round(length,2),'nets',nets)
