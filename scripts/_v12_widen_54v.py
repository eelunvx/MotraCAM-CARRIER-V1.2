import pcbnew
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'; b=pcbnew.LoadBoard(P); mm=pcbnew.FromMM; tom=pcbnew.ToMM
trks=list(b.GetTracks())
tgt=None
for t in trks:
 if isinstance(t,pcbnew.PCB_VIA) or t.GetNetname()!='20V_PROTECTED' or t.GetLayer()!=pcbnew.B_Cu: continue
 s,e=t.GetStart(),t.GetEnd(); a=(round(tom(s.x),2),round(tom(s.y),2)); c=(round(tom(e.x),2),round(tom(e.y),2))
 if {a,c}=={(54.10,30.90),(54.10,9.10)}: tgt=t
print('found',tgt is not None)
if tgt: b.Remove(tgt)
net=b.FindNet('20V_PROTECTED'); pt=lambda x,y: pcbnew.VECTOR2I(mm(x),mm(y))
for x1,y1,x2,y2,w in [(54.10,9.10,54.10,22.80,0.4),(54.10,22.80,54.10,30.90,0.4)]:
 t=pcbnew.PCB_TRACK(b); t.SetStart(pt(x1,y1)); t.SetEnd(pt(x2,y2)); t.SetWidth(mm(w)); t.SetLayer(pcbnew.B_Cu); t.SetNet(net); b.Add(t)
b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(P)
