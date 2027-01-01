import pcbnew
P='/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb';b=pcbnew.LoadBoard(P);mm=pcbnew.ToMM
def eq(p,x,y,t=0.03): return abs(p[0]-x)<t and abs(p[1]-y)<t
rem=[]
for t in list(b.GetTracks()):
 if isinstance(t,pcbnew.PCB_VIA): continue
 n=t.GetNetname();s=t.GetStart();e=t.GetEnd();p=(mm(s.x),mm(s.y));q=(mm(e.x),mm(e.y))
 if n=='3V3_SENSOR' and t.GetLayer()==pcbnew.B_Cu and ((eq(p,3.05,26.35) and eq(q,3.00,26.35)) or (eq(q,3.05,26.35) and eq(p,3.00,26.35))): rem.append(t)
 if n=='CM0_GLOBAL_EN' and t.GetLayer()==pcbnew.F_Cu:
  if (eq(p,15.60,18.60) and eq(q,13.20,18.60)) or (eq(q,15.60,18.60) and eq(p,13.20,18.60)) or (eq(p,13.20,18.60) and eq(q,13.20,18.50)) or (eq(q,13.20,18.60) and eq(p,13.20,18.50)): rem.append(t)
print('rem',len(rem))
for t in rem: print(' ',t.GetNetname(),t.GetLayerName(),round(mm(t.GetLength()),2)); b.Remove(t)
pcbnew.SaveBoard(P,b)
