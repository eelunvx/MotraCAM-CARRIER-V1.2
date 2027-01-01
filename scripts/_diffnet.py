import pcbnew
mm=pcbnew.ToMM
def load(p):
 b=pcbnew.LoadBoard(p); d={}
 for net in ['SHUTTER_SENSOR','ILM_5V','LED_A']:
  segs=[];vias=[]
  for t in b.GetTracks():
   if t.GetNetname()!=net: continue
   if isinstance(t,pcbnew.PCB_VIA):
    q=t.GetPosition(); vias.append((round(mm(q.x),2),round(mm(q.y),2)))
   else:
    s=t.GetStart();e=t.GetEnd(); a=(round(mm(s.x),2),round(mm(s.y),2));c=(round(mm(e.x),2),round(mm(e.y),2))
    segs.append((t.GetLayer(),)+tuple(sorted([a,c])))
  d[net]=(segs,vias)
 return d
A=load('/work/audit/_stage72_final.kicad_pcb'); B=load('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
for net in A:
 sa,va=A[net]; sb,vb=B[net]; print('\n',net,'A',len(sa),len(va),'B',len(sb),len(vb))
 add=[s for s in sb if s not in sa]; rem=[s for s in sa if s not in sb]
 print(' added',len(add),'removed',len(rem),'via add',set(vb)-set(va),'via rem',set(va)-set(vb))
 print(' added bbox:')
 if add:
  xs=[p[1] for s in add for p in s[2:]];ys=[p[2] for s in add for p in s[2:]]
  print('  ',round(min(xs),1),round(min(ys),1),round(max(xs),1),round(max(ys),1))
  for s in add[:8]: print('   ',s)
