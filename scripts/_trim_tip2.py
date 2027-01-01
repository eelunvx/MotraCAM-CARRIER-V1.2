import pcbnew
P='/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb';b=pcbnew.LoadBoard(P);mm=pcbnew.ToMM
def eq(p,x,y,t=0.03): return abs(p[0]-x)<t and abs(p[1]-y)<t
rem=[]
for t in list(b.GetTracks()):
 if isinstance(t,pcbnew.PCB_VIA) or t.GetNetname()!='3V3_SENSOR' or t.GetLayer()!=pcbnew.B_Cu: continue
 s=t.GetStart();e=t.GetEnd();p=(mm(s.x),mm(s.y));q=(mm(e.x),mm(e.y))
 if (eq(p,3.0,26.5) and eq(q,2.95,26.5)) or (eq(q,3.0,26.5) and eq(p,2.95,26.5)): rem.append(t)
print('rem',len(rem))
for t in rem: b.Remove(t)
pcbnew.SaveBoard(P,b)
