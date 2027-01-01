import pcbnew,json
plan=json.load(open('/work/audit/_plan_final.json'))
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'; b=pcbnew.LoadBoard(P); n=0
for t in list(b.GetTracks()):
 if isinstance(t,pcbnew.PCB_VIA): continue
 u=t.m_Uuid.AsString()
 if u in plan:
  t.SetWidth(pcbnew.FromMM(plan[u]['w'])); n+=1
b.BuildConnectivity(); print('save',b.Save('/work/audit/_polish_power.kicad_pcb'),'n',n)
