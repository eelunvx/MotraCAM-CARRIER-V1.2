import pcbnew
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'; b=pcbnew.LoadBoard(P); mm=pcbnew.FromMM; tom=pcbnew.ToMM
rm=[]
for t in b.GetTracks():
 if t.GetNetname()!='CSI_CK_P': continue
 if isinstance(t,pcbnew.PCB_VIA):
  p=t.GetPosition(); x,y=round(tom(p.x),2),round(tom(p.y),2)
  if (x,y) in [(17.0,38.8),(18.8,38.8)]: rm.append(t)
 else:
  s,e=t.GetStart(),t.GetEnd(); a=(round(tom(s.x),2),round(tom(s.y),2)); c=(round(tom(e.x),2),round(tom(e.y),2))
  if t.GetLayer()==pcbnew.F_Cu and {a,c}=={(18.8,38.8),(17.0,38.8)}: rm.append(t)
for t in rm: b.Remove(t)
print('removed',len(rm))
NET=b.FindNet('CSI_CK_P')
def pt(x,y): return pcbnew.VECTOR2I(mm(x),mm(y))
for x1,y1,x2,y2 in [(19.9,38.8,18.8,38.8),(18.8,38.8,17.0,38.8)]:
 t=pcbnew.PCB_TRACK(b); t.SetStart(pt(x1,y1)); t.SetEnd(pt(x2,y2)); t.SetWidth(mm(0.15)); t.SetLayer(pcbnew.B_Cu); t.SetNet(NET); b.Add(t)
b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(P); print('saved')
