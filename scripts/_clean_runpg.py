import pcbnew
P='/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb';b=pcbnew.LoadBoard(P);mm=pcbnew.ToMM
def eq(p,x,y,t=0.03): return abs(p[0]-x)<t and abs(p[1]-y)<t
rem=[]
for t in list(b.GetTracks()):
 if t.GetNetname()!='CM0_RUN_PG': continue
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition()
  if eq((mm(q.x),mm(q.y)),4.35,15.85,0.05): rem.append((t,'via4.35'))
 else:
  s=t.GetStart();e=t.GetEnd();p=(mm(s.x),mm(s.y));q=(mm(e.x),mm(e.y))
  if t.GetLayer()==pcbnew.B_Cu and ((eq(p,19.05,15.85) and eq(q,19.05,23.2)) or (eq(q,19.05,15.85) and eq(p,19.05,23.2))):
   rem.append((t,'B vert7.35'))
  if t.GetLayer()==pcbnew.B_Cu and ((eq(p,10.15,15.85) and eq(q,4.35,15.85)) or (eq(q,10.15,15.85) and eq(p,4.35,15.85))):
   rem.append((t,'B horiz4.35-10.15'))
for t,m in rem: print('REM',m); b.Remove(t)
pcbnew.SaveBoard(P,b)
