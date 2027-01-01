import json,math
import numpy as np
A=json.load(open('audit/v12_footprints.json'))
by={a['ref']:a for a in A}
fixed={
'H1':(4,4),'H2':(86,4),'H3':(4,76),'H4':(86,76),
'J1':(5.0,19.7),'J6':(4.5,35.0),'J4':(4.5,54.0),'J3':(28.4,8.52),'J5':(80.5,16.5),'J2':(36.0,75.83),
'U6':(34.0,40.0),
'U7':(75.0,66.0),
'U14':(66.0,34.0),'U8':(66.0,47.0),'U10':(66.0,56.0),'U15':(66.0,64.0),
'U9':(82.0,34.0),'U11':(82.0,42.0),'U12':(82.0,50.0),'U13':(82.0,58.0),
'U1':(56.0,6.0),'L1':(65.0,6.0),'D3':(56.0,15.0),
'D1':(17.5,5.5),'D2':(17.5,14.5),'F1':(11.0,4.5),'D5':(8.0,69.0),'U2':(23.0,67.5),'U3':(15.0,66.5),'U4':(10.5,43.0)
}

def bbox(a,x,y):
 return (x+a['lx'],y+a['ty'],x+a['rx'],y+a['by'])
def overlap(r,s,g=0):
 return not (r[2]+g<=s[0] or s[2]+g<=r[0] or r[3]+g<=s[1] or s[3]+g<=r[1])
# fixed collision report
fk=list(fixed)
for i in range(len(fk)):
 for j in range(i+1,len(fk)):
  r1=bbox(by[fk[i]],*fixed[fk[i]]);r2=bbox(by[fk[j]],*fixed[fk[j]])
  if overlap(r1,r2,0.0): print('FIXED OVERLAP',fk[i],fk[j],r1,r2)

moves=[a for a in A if a['ref'] not in fixed]
idx={a['ref']:i for i,a in enumerate(moves)}
n=len(moves)
# build net affinity; ignore GND and very high fanout
edges={}
for a in A:
 for net,pins in a['nets'].items():
  if net=='GND' or net.startswith('unconnected'): continue
  users=[b['ref'] for b in A if net in b['nets']]
  users=list(dict.fromkeys(users))
  k=len(users)
  if k<2: continue
  if k>10: continue
  w=1.0/max(1,k-1)
  for i in range(k):
   for j in range(i+1,k):
    u,v=users[i],users[j]
    if u in fixed and v in fixed: continue
    key=(u,v) if u<v else (v,u)
    edges[key]=edges.get(key,0)+w
# QP
L=np.zeros((n,n)); bvec=np.zeros((n,2)); deg=np.zeros(n)
for (u,v),w in edges.items():
 if u in fixed and v in fixed: continue
 if u in fixed:
  j=idx[v]; L[j,j]+=w; deg[j]+=w; bvec[j]+=w*np.array(fixed[u])
 elif v in fixed:
  i=idx[u]; L[i,i]+=w; deg[i]+=w; bvec[i]+=w*np.array(fixed[v])
 else:
  i,j=idx[u],idx[v]
  L[i,i]+=w; L[j,j]+=w; L[i,j]-=w; L[j,i]-=w; deg[i]+=w; deg[j]+=w
# tiny regularization to center to avoid singular
for i in range(n):
 L[i,i]+=0.02; bvec[i]+=0.02*np.array([45.0,41.0])
try:
 P=np.linalg.solve(L,bvec)
except Exception as e:
 print('solve err',e); P=np.tile(np.array([45.,41.]),(n,1))
# No-edge components: spread targets across some open spots (will legalize)
noedge=[a['ref'] for i,a in enumerate(moves) if deg[i]<1e-9]
print('nodes',n,'edges',len(edges),'noedge',noedge)

# obstacles: fixed bboxes inflated per-ref
placed=[] # (ref, rect)
def infl(ref):
 if ref=='U6': return 2.2
 if ref.startswith('H'): return 0.4
 if ref in ('J1','J2','J3','J4','J5','J6','U7'): return 0.6
 return 0.5
for ref,(x,y) in fixed.items():
 r=bbox(by[ref],x,y); g=infl(ref); placed.append((ref,(r[0]-g,r[1]-g,r[2]+g,r[3]+g)))
# pre-generate candidate offsets in spiral-ish sorted by radius
offs=[]
for ix in range(-180,181):
 for iy in range(-160,161):
  dx=ix*0.5; dy=iy*0.5
  d=dx*dx+dy*dy
  if d<=70*70: offs.append((d,dx,dy))
offs.sort()
# Order movable: large area first, then degree
moves_sorted=sorted(moves,key=lambda a:-(a['w']*a['h']+0.2*math.sqrt(max(0,0))))
# Actually prioritize large area & connected; all QP desired fixed
res={}
for a in moves_sorted:
 ref=a['ref']; i=idx[ref]; tx,ty=P[i]
 # constrain target inside board
 tx=min(89.0,max(1.0,tx)); ty=min(79.0,max(1.0,ty))
 ok=None
 for d,dx,dy in offs:
  x=tx+dx; y=ty+dy
  r=bbox(a,x,y)
  if r[0]<0.35 or r[1]<0.35 or r[2]>89.65 or r[3]>79.65: continue
  bad=False
  for pr,rr in placed:
   if overlap(r,rr,0.0): bad=True; break
  if not bad:
   ok=(x,y,r); break
 if not ok:
  print('NO FIT',ref,a['w'],a['h'],tx,ty); ok=(45,40,bbox(a,45,40))
 res[ref]=[round(ok[0],2),round(ok[1],2)]
 rr=bbox(a,ok[0],ok[1]); placed.append((ref,(rr[0]-0.25,rr[1]-0.25,rr[2]+0.25,rr[3]+0.25)))
# Output all positions
out={k:[round(v[0],2),round(v[1],2)] for k,v in fixed.items()}
out.update(res)
json.dump(out,open('audit/v12_new_positions.json','w'),indent=1)
print('placed',len(out))
# simple HPWL estimate using pad positions impossible here; print no fit none
