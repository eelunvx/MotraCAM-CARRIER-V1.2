import pcbnew
P='/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb';b=pcbnew.LoadBoard(P);mm=pcbnew.ToMM
def eq(p,x,y,t=0.03): return abs(p[0]-x)<t and abs(p[1]-y)<t
rem=[]
for t in list(b.GetTracks()):
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition();p=(mm(q.x),mm(q.y));n=t.GetNetname()
  if (n=='CM0_RUN_PG' and eq(p,10.15,15.85,0.05)) or (n=='CSI_D2_P' and eq(p,7.0,30.0,0.05)):
   rem.append(t); continue
 n=t.GetNetname();L=mm(t.GetLength());s=t.GetStart();e=t.GetEnd();p=(mm(s.x),mm(s.y));q=(mm(e.x),mm(e.y))
 if n=='3V3_SENSOR' and t.GetLayer()==pcbnew.F_Cu and ((eq(p,12.53,5.03) and eq(q,12.0,5.5)) or (eq(q,12.53,5.03) and eq(p,12.0,5.5))): rem.append(t)
 elif n=='3V3_SENSOR' and t.GetLayer()==pcbnew.B_Cu and ((eq(p,3.05,25.8) and eq(q,3.05,26.35)) or (eq(q,3.05,25.8) and eq(p,3.05,26.35))): rem.append(t)
 elif n=='CSI_CK_N' and t.GetLayer()==pcbnew.F_Cu and abs(L-2.25)<0.03 and ((eq(p,7.9,19.5) and eq(q,10.15,19.5)) or (eq(q,7.9,19.5) and eq(p,10.15,19.5))): rem.append(t)
print('rem count',len(rem))
for t in rem:
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition();print(' via',t.GetNetname(),round(mm(q.x),2),round(mm(q.y),2))
 else: print(' trk',t.GetNetname(),t.GetLayerName(),round(mm(t.GetLength()),2))
 b.Remove(t)
pcbnew.SaveBoard(P,b)
