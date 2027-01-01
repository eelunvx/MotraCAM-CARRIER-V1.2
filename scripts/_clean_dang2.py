import pcbnew
P='/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb';b=pcbnew.LoadBoard(P);mm=pcbnew.ToMM
segs=[
 ('3V3_SENSOR','F',(12.53,5.03),(12.00,5.50)),
 ('3V3_SENSOR','B',(3.05,25.80),(3.05,26.35)),
 ('CM0_GLOBAL_EN','F',(13.20,18.60),(13.20,18.50)),
 ('CM0_RUN_PG','B',(19.05,15.85),(19.05,23.20)),
 ('CM0_RUN_PG','B',(10.15,15.85),(4.35,15.85)),
 ('CSI_CK_N','F',(7.90,19.50),(10.15,19.50)),
 ('CSI_D2_P','B',(7.00,28.15),(7.00,30.00)),
 ('CSI_D2_P','B',(10.15,28.15),(7.00,28.15)),
]
vias=[('CM0_RUN_PG',4.35,15.85),('CSI_D2_P',7.00,30.00)]
def eq(p,x,y,tol=0.02): return abs(p[0]-x)<tol and abs(p[1]-y)<tol
def same(s,e,a,c): return (eq(s,*a) and eq(e,*c)) or (eq(s,*c) and eq(e,*a))
rem=[]
for t in list(b.GetTracks()):
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition(); x,y=mm(q.x),mm(q.y)
  for n,vx,vy in vias:
   if t.GetNetname()==n and eq((x,y),vx,vy,0.05): rem.append((t,'via '+n)); break
  continue
 if t.GetLayer() not in (pcbnew.F_Cu,pcbnew.B_Cu): continue
 ly='F' if t.GetLayer()==pcbnew.F_Cu else 'B'
 s=t.GetStart();e=t.GetEnd(); p=(mm(s.x),mm(s.y)); q=(mm(e.x),mm(e.y))
 for n,l,a,c in segs:
  if t.GetNetname()==n and ly==l and same(p,q,a,c): rem.append((t,'seg '+n+' '+str(a)+'->'+str(c))); break
for t,msg in rem: print('REM',msg); b.Remove(t)
pcbnew.SaveBoard(P,b)
