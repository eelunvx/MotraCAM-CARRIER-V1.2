import pcbnew
P='/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb';b=pcbnew.LoadBoard(P);mm=pcbnew.ToMM
segs=[((2.90,26.80),(2.85,26.80)),((2.90,26.65),(2.90,26.80)),((2.85,26.80),(2.85,26.95)),((2.85,26.95),(2.80,26.95)),((2.95,26.65),(2.90,26.65))]
def eq(p,x,y,t=0.03): return abs(p[0]-x)<t and abs(p[1]-y)<t
def same(p,q,a,c): return (eq(p,*a) and eq(q,*c)) or (eq(p,*c) and eq(q,*a))
rem=[]
for t in list(b.GetTracks()):
 if isinstance(t,pcbnew.PCB_VIA) or t.GetNetname()!='3V3_SENSOR' or t.GetLayer()!=pcbnew.B_Cu: continue
 s=t.GetStart();e=t.GetEnd();p=(mm(s.x),mm(s.y));q=(mm(e.x),mm(e.y))
 for a,c in segs:
  if same(p,q,a,c): rem.append(t); break
print('rem',len(rem))
for t in rem: b.Remove(t)
pcbnew.SaveBoard(P,b)
