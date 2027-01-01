import pcbnew, os
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
nets=set(x.strip() for x in os.environ.get('NETS','').split(',') if x.strip())
tracks=list(b.GetTracks())
rm=[t for t in tracks if t.GetNetname() in nets]
print('remove',len(rm),'for nets',sorted(nets),flush=True)
for t in rm:
 b.Remove(t)
b.Save('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
print('saved',flush=True)