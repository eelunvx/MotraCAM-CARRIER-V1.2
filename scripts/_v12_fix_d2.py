import pcbnew, math
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'; b=pcbnew.LoadBoard(P); mm=pcbnew.FromMM; tom=pcbnew.ToMM
# locate CSI_D2_N B segment 27.2,48.1 -> 12.6,33.5
rem=0
for t in list(b.GetTracks()):
 if isinstance(t,pcbnew.PCB_VIA) or t.GetNetname()!='CSI_D2_N' or t.GetLayer()!=pcbnew.B_Cu: continue
 s,e=t.GetStart(),t.GetEnd(); a=(round(tom(s.x),2),round(tom(s.y),2)); c=(round(tom(e.x),2),round(tom(e.y),2))
 if {a,c}=={(27.2,48.1),(12.6,33.5)}: b.Remove(t); rem+=1
print('removed seg',rem)
NET=b.FindNet('CSI_D2_N')
def pt(x,y): return pcbnew.VECTOR2I(mm(x),mm(y))
def trk(x1,y1,x2,y2,w,layer):
 t=pcbnew.PCB_TRACK(b); t.SetStart(pt(x1,y1)); t.SetEnd(pt(x2,y2)); t.SetWidth(mm(w)); t.SetLayer(layer); t.SetNet(NET); b.Add(t)
def via(x,y):
 v=pcbnew.PCB_VIA(b); v.SetPosition(pt(x,y)); v.SetWidth(mm(0.6)); v.SetDrill(mm(0.3)); v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu); v.SetNet(NET); b.Add(v)
# B: to via A, split; via B resumes; detour U-loop; join diagonal
trk(27.2,48.1,25.6,46.5,0.15,pcbnew.B_Cu); via(25.6,46.5)
# F bridge A->B
trk(25.6,46.5,24.8,45.7,0.15,pcbnew.F_Cu); via(24.8,45.7)
# B detour from B via to (24.0,44.9)->(24.0,49.4)->(19.0,49.4)->(19.0,39.9)->(12.6,33.5)
trk(24.8,45.7,24.0,44.9,0.15,pcbnew.B_Cu)
trk(24.0,44.9,24.0,49.4,0.15,pcbnew.B_Cu)
trk(24.0,49.4,19.0,49.4,0.15,pcbnew.B_Cu)
trk(19.0,49.4,19.0,39.9,0.15,pcbnew.B_Cu)
trk(19.0,39.9,12.6,33.5,0.15,pcbnew.B_Cu)
b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(P); print('saved')
