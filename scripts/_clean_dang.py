import pcbnew
P='/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb';b=pcbnew.LoadBoard(P);mm=pcbnew.ToMM
def near(x,y,a,b_,tol=0.03): return abs(x-a)<tol and abs(y-b_)<tol
rem=[]
for t in list(b.GetTracks()):
 n=t.GetNetname(); L=mm(t.GetLength())
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition();x,y=mm(q.x),mm(q.y)
  if (n=='CSI_D2_P' and near(x,y,7.0,30.0,0.05)) or (n=='CM0_RUN_PG' and near(x,y,4.35,15.85,0.05)):
   rem.append((t,'via '+n+' %.2f,%.2f'%(x,y))); continue
 s=t.GetStart();e=t.GetEnd();x1,y1,x2,y2=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
 key=None
 if n=='3V3_SENSOR' and t.GetLayer()==pcbnew.F_Cu and abs(L-0.708)<0.02: key='stub 3V3 F'
 elif n=='3V3_SENSOR' and t.GetLayer()==pcbnew.B_Cu and abs(L-0.55)<0.02 and near(x1,y1,3.05,25.8) or (n=='3V3_SENSOR' and t.GetLayer()==pcbnew.B_Cu and abs(L-0.55)<0.02 and near(x2,y2,3.05,25.8)): key='stub 3V3 B'
 elif n=='CM0_GLOBAL_EN' and t.GetLayer()==pcbnew.F_Cu and abs(L-0.1)<0.01 and (near(x1,y1,13.2,18.6) or near(x2,y2,13.2,18.6)): key='stub GLOBAL_EN'
 elif n=='CM0_RUN_PG' and t.GetLayer()==pcbnew.B_Cu and abs(L-7.35)<0.05: key='spur RUNPG B vert'
 elif n=='CM0_RUN_PG' and t.GetLayer()==pcbnew.B_Cu and abs(L-5.8)<0.05: key='spur RUNPG B horiz'
 elif n=='CSI_CK_N' and t.GetLayer()==pcbnew.F_Cu and abs(L-2.25)<0.03: key='spur CKN F'
 elif n=='CSI_D2_P' and t.GetLayer()==pcbnew.B_Cu and ((abs(L-3.15)<0.05 and (near(x1,y1,10.15,28.15) or near(x2,y2,10.15,28.15))) or (abs(L-1.85)<0.05 and (near(x1,y1,7.0,30.0) or near(x2,y2,7.0,30.0)))):
  key='spur D2P B branch'
 if key: rem.append((t,key+' %.2f,%.2f->%.2f,%.2f'%(x1,y1,x2,y2)))
for t,d in rem:
 print('REM',d); b.Remove(t)
pcbnew.SaveBoard(P,b)
