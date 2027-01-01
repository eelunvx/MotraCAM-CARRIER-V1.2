import pcbnew, math
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'; b=pcbnew.LoadBoard(P); mm=pcbnew.FromMM; tom=pcbnew.ToMM
A=(21.4,62.3); Bp=(28.9,69.8); d=0.9; f=2.0
rem=0
for t in list(b.GetTracks()):
 if isinstance(t,pcbnew.PCB_VIA) or t.GetNetname()!='USB_DN' or t.GetLayer()!=pcbnew.B_Cu: continue
 s,e=t.GetStart(),t.GetEnd(); a=(round(tom(s.x),2),round(tom(s.y),2)); c=(round(tom(e.x),2),round(tom(e.y),2))
 if {a,c}=={A,Bp}: b.Remove(t); rem+=1
NET=b.FindNet('USB_DN')
def pt(x,y): return pcbnew.VECTOR2I(mm(x),mm(y))
def trk(x1,y1,x2,y2):
 t=pcbnew.PCB_TRACK(b); t.SetStart(pt(x1,y1)); t.SetEnd(pt(x2,y2)); t.SetWidth(mm(0.15)); t.SetLayer(pcbnew.B_Cu); t.SetNet(NET); b.Add(t)
total=math.hypot(Bp[0]-A[0],Bp[1]-A[1]); ux,uy=(Bp[0]-A[0])/total,(Bp[1]-A[1])/total
def P(s): return (A[0]+ux*s, A[1]+uy*s)
gaps=[1.5,3.0]; cur=0.0; prev=A
for g in gaps:
 p0=P(cur+g); cur+=g+f
 trk(prev[0],prev[1],p0[0],p0[1])
 q1=(p0[0],p0[1]+d); q2=(p0[0]+ux*f, p0[1]+d+uy*f); p1=P(cur)
 trk(p0[0],p0[1],q1[0],q1[1]); trk(q1[0],q1[1],q2[0],q2[1]); trk(q2[0],q2[1],p1[0],p1[1])
 prev=p1
trk(prev[0],prev[1],Bp[0],Bp[1])
b.BuildConnectivity()
print('removed',rem,'save',b.Save(P))
