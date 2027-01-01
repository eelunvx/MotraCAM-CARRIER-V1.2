import pcbnew, math, json
import numpy as np
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'
b=pcbnew.LoadBoard(P); mm=pcbnew.ToMM
# read all footprint current bboxes relative to position (rotation preserved)
A=[]
for f in b.GetFootprints():
    r=f.GetReference(); pos=f.GetPosition(); bb=f.GetBoundingBox(False,False)
    nets={}
    for p in f.Pads():
        n=p.GetNetname()
        if n: nets.setdefault(n,[]).append(p.GetNumber())
    A.append({'ref':r,'val':f.GetValue(),'lx':mm(bb.GetLeft()-pos.x),'ty':mm(bb.GetTop()-pos.y),
              'rx':mm(bb.GetRight()-pos.x),'by':mm(bb.GetBottom()-pos.y),
              'w':mm(bb.GetWidth()),'h':mm(bb.GetHeight()),'nets':nets})
by={a['ref']:a for a in A}

# Fixed electrical/mechanical anchors (all coordinates mm)
fixed={
 'H1':(4,4),'H2':(86,4),'H3':(4,76),'H4':(86,76),
 'J1':(5.0,19.7),'J6':(4.5,35.0),'J4':(4.5,54.0),'J3':(28.4,8.52),
 'J5':(80.5,16.5),'J2':(36.0,75.83),
 'U6':(34.0,40.0),
 # input protection & sensor-side connector chain
 'F1':(11.0,4.5),'D1':(17.5,5.5),'D2':(17.5,14.5),'F2':(8.42,39.14),'U4':(10.5,43.0),'D5':(8.0,69.0),
 # 5V buck fixed at top
 'U1':(56.0,6.0),'L1':(65.0,6.0),'D3':(56.0,15.0),
 # fixed THVD decoupling directly below U7
 'C29':(48.6,19.6),
 # U7 RS-485 moved adjacent to J3, not bottom-right
 'U7':(46.0,13.0),
 # power/eFuse/LDO in right-side power column next to U6 5V pins
 'U3':(59.0,29.0),'U2':(60.0,41.0),
 # logic spread on right side; decoupling clusters fill gaps
 'U14':(69.5,35.0),'U8':(69.5,47.0),'U10':(69.5,59.0),'U15':(69.5,67.0),
 'U9':(82.0,35.0),'U11':(82.0,45.0),'U12':(82.0,55.0),'U13':(82.0,64.0),
}
# Explicit owners for power-only decoupling / testpoints (problem in previous pass)
OWNER={
 'C1':'U2','C12':'U4','C2':'U2','C13':'U2','C11':'U3','C15':'U3','C17':'U3','C7':'U3',
 'C6':'U1','C8':'U1','C18':'U4','C24':'U4','C25':'J1','C23':'J5',
 'C19':'U6','C20':'U6','C21':'U6','C22':'U6',
 'C26':'U8','C28':'U8','C36':'J3','C27':'U11','C16':'U11','C30':'U10',
 'C37':'U15','C31':'U9','C29':'U7','C14':'U14','C34':'U14','C35':'U14','C33':'U14',
 'R13':'J4','R42':'J3','R45':'LED1',
 'TP1':'U2','TP2':'U3','TP3':'U3','TP4':'U14','TP5':'U4','TP6':'J4','TP8':'U8',
 'TP9':'J2','TP10':'U11','TP20':'J4','TP21':'J4','TP27':'U14','TP28':'U6',
}

def bbox(a,x,y): return (x+a['lx'],y+a['ty'],x+a['rx'],y+a['by'])
def overlap(r,s,g=0): return not (r[2]+g<=s[0] or s[2]+g<=r[0] or r[3]+g<=s[1] or s[3]+g<=r[1])
fk=list(fixed)
for i in range(len(fk)):
 for j in range(i+1,len(fk)):
  r1=bbox(by[fk[i]],*fixed[fk[i]]);r2=bbox(by[fk[j]],*fixed[fk[j]])
  if overlap(r1,r2,0.0): print('FIXED OVERLAP',fk[i],fk[j],[round(v,2) for v in r1],[round(v,2) for v in r2])

moves=[a for a in A if a['ref'] not in fixed]
idx={a['ref']:i for i,a in enumerate(moves)}
n=len(moves)
edges={}
def add_edge(u,v,w):
 if u==v: return
 key=(u,v) if u<v else (v,u)
 edges[key]=edges.get(key,0.0)+w
# signal net affinity; keep existing heuristic
for a in A:
 for net,pins in a['nets'].items():
  if net in {'GND','3V3_MCU','3V3_SENSOR','5V_BUCK','5V_CM0','CM0_3V3','CM0_1V8','20V_PROTECTED','20V_IR','PORT_VCC_FUSED','PORT_VCC_RAW','IGND','CHASSIS_GND'} or net.startswith('unconnected'): continue
  users=[x['ref'] for x in A if net in x['nets']]
  users=list(dict.fromkeys(users)); k=len(users)
  if k<2 or k>10: continue
  w=1.0/max(1,k-1)
  for ii in range(k):
   for jj in range(ii+1,k): add_edge(users[ii],users[jj],w)
# explicit owner edges (strong)
for r,o in OWNER.items():
 if r in by and o in by: add_edge(r,o,3.0)

L=np.zeros((n,n)); bvec=np.zeros((n,2)); deg=np.zeros(n)
def ppos(r):
 if r in fixed: return np.array(fixed[r],float)
 return None
for (u,v),w in edges.items():
 if u in fixed and v in fixed: continue
 if u in fixed or v in fixed:
  if u in fixed: j=idx[v]; p=np.array(fixed[u],float)
  else: j=idx[u]; p=np.array(fixed[v],float)
  L[j,j]+=w; deg[j]+=w; bvec[j]+=w*p
 else:
  i,j=idx[u],idx[v]
  L[i,i]+=w; L[j,j]+=w; L[i,j]-=w; L[j,i]-=w; deg[i]+=w; deg[j]+=w
# tiny center prior for unanchored balance
for i in range(n):
 L[i,i]+=0.02; bvec[i]+=0.02*np.array([47.0,42.0])
P=nodal=np.linalg.solve(L,bvec)
noedge=[moves[i]['ref'] for i in range(n) if deg[i]<1e-9]
print('nodes',n,'edges',len(edges),'noedge',noedge)

# legalize with bbox rectangles
placed=[]
def infl(ref):
 if ref=='U6': return 2.0
 if ref.startswith('H'): return 0.5
 if ref in ('J1','J2','J3','J4','J5','J6','U1','L1','D3','U7','U3','U2','U14','U8','U10','U15','U9','U11','U12','U13','U4','F1','F2','D1','D2','D5'): return 0.55
 return 0.5
for ref,(x,y) in fixed.items():
 r=bbox(by[ref],x,y); g=infl(ref); placed.append((ref,(r[0]-g,r[1]-g,r[2]+g,r[3]+g)))
offs=[]
for ix in range(-180,181):
 for iy in range(-160,161):
  dx=ix*0.5; dy=iy*0.5; d=dx*dx+dy*dy
  if d<=70*70: offs.append((d,dx,dy))
offs.sort()
moves_sorted=sorted(moves,key=lambda a:-(a['w']*a['h']+0.1*deg[idx[a['ref']]]))
res={}
for a in moves_sorted:
 ref=a['ref']; i=idx[ref]; tx,ty=P[i]
 tx=min(89.0,max(1.0,tx)); ty=min(79.0,max(1.0,ty))
 # tiny deterministic tie-break offset based on ref hash for target center
 h=sum(ord(c) for c in ref)*0.37
 tx+=math.cos(h)*0.05; ty+=math.sin(h)*0.05
 ok=None
 for d,dx,dy in offs:
  x=tx+dx; y=ty+dy; r=bbox(a,x,y)
  if r[0]<0.35 or r[1]<0.35 or r[2]>89.65 or r[3]>79.65: continue
  bad=False
  for pr,rr in placed:
   if overlap(r,rr,0.0): bad=True; break
  if not bad: ok=(x,y,r); break
 if not ok:
  print('NO FIT',ref,round(a['w'],1),round(a['h'],1),round(tx,1),round(ty,1)); ok=(tx,ty,bbox(a,tx,ty))
 res[ref]=[round(ok[0],2),round(ok[1],2)]
 rr=ok[2]; placed.append((ref,(rr[0]-0.50,rr[1]-0.50,rr[2]+0.50,rr[3]+0.50)))
out={k:[round(v,2) for v in fixed[k]] for k in fixed}; out.update(res)
json.dump(out,open('/work/audit/v12_opt2c_positions.json','w'),indent=1)
print('placed',len(out))
