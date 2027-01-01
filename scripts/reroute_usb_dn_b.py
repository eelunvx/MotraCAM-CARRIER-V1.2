import pcbnew, math, heapq, numpy as np
F=pcbnew.F_Cu; B=pcbnew.B_Cu; G=0.05; S=20; N=1601
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
net=b.FindNet('USB_DN'); nc=net.GetNetCode()
ownerF=np.zeros((N,N),np.int32); ownerB=np.zeros((N,N),np.int32); viaMask=np.zeros((N,N),bool)
def rect(arr,x0,y0,x1,y1,val):
    a=max(0,int(math.floor(x0*S-1e-9))); c=min(N-1,int(math.ceil(x1*S+1e-9))); e=max(0,int(math.floor(y0*S-1e-9))); f=min(N-1,int(math.ceil(y1*S+1e-9)))
    if a>c or e>f: return
    sub=arr[e:f+1,a:c+1]; sub[sub==0]=val
def mark_geom(L,x0,y0,x1,y1,nc): rect(ownerF if L==F else ownerB,x0,y0,x1,y1,nc)
def mark_via(x,y,nc): rect(ownerF,x-.3,y-.3,x+.3,y+.3,nc); rect(ownerB,x-.3,y-.3,x+.3,y+.3,nc); rect(viaMask,x-.02,y-.02,x+.02,y+.02,1)
for fp in b.GetFootprints():
    for p in fp.Pads():
        bb=p.GetBoundingBox(); x0=pcbnew.ToMM(bb.GetX()); y0=pcbnew.ToMM(bb.GetY()); x1=x0+pcbnew.ToMM(bb.GetWidth()); y1=y0+pcbnew.ToMM(bb.GetHeight()); pnc=p.GetNetCode() if p.GetNetCode()>0 else -1
        pth=p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH,pcbnew.PAD_ATTRIB_NPTH)
        if pth or p.IsOnLayer(F): mark_geom(F,x0,y0,x1,y1,pnc)
        if pth or p.IsOnLayer(B): mark_geom(B,x0,y0,x1,y1,pnc)
        if pth: rect(viaMask,x0-.5,y0-.5,x1+.5,y1+.5,1)
for t in b.GetTracks():
    bb=t.GetBoundingBox(); x0=pcbnew.ToMM(bb.GetX()); y0=pcbnew.ToMM(bb.GetY()); x1=x0+pcbnew.ToMM(bb.GetWidth()); y1=y0+pcbnew.ToMM(bb.GetHeight()); tnc=t.GetNetCode() if t.GetNetCode()>0 else -1
    if isinstance(t,pcbnew.PCB_VIA): mark_via(pcbnew.ToMM(t.GetPosition().x),pcbnew.ToMM(t.GetPosition().y),tnc)
    else: mark_geom(t.GetLayer(),x0,y0,x1,y1,tnc)
for i in range(N):
    if i<12 or i>N-14: ownerB[:,i]=-1; ownerB[i,:]=-1
    if i<8 or i>N-9: viaMask[:,i]=1; viaMask[i,:]=1
def dilate(mask,r):
    out=np.zeros_like(mask)
    for dy in range(-r,r+1):
        for dx in range(-r,r+1):
            if dx*dx+dy*dy>r*r: continue
            ys0=max(0,dy); ys1=min(N,N+dy); xs0=max(0,dx); xs1=min(N,N+dx)
            out[ys0:ys1,xs0:xs1] |= mask[ys0-dy:ys1-dy,xs0-dx:xs1-dx]
    return out
sx,sy,tx,ty=39.5,74.8,19.0,59.8
src=(int(round(sy*S)),int(round(sx*S))); tgt=(int(round(ty*S)),int(round(tx*S)))
for yy,xx in [src,tgt]: viaMask[yy-15:yy+16,xx-15:xx+16]=False
bad=(ownerB!=0)&(ownerB!=nc); allow=~dilate(bad,6); vd=dilate(viaMask,12)
INF=1<<30; dist={src:0}; prev={src:None}; h=[]; cnt=0
heapq.heappush(h,(20*(abs(src[0]-tgt[0])+abs(src[1]-tgt[1])),0,cnt,src)); exp=0
while h:
    f,d,_,s=heapq.heappop(h); exp+=1
    if exp>4000000: print('LIMIT'); break
    if d!=dist.get(s): continue
    if s==tgt: break
    y,x=s
    for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)):
        ny,nx=y+dy,x+dx
        if ny<12 or nx<12 or ny>N-13 or nx>N-13 or not allow[ny,nx] or vd[ny,nx]: continue
        ns=(ny,nx); nd=d+10
        if nd<dist.get(ns,INF):
            dist[ns]=nd; prev[ns]=s; heapq.heappush(h,(nd+20*(abs(ny-tgt[0])+abs(nx-tgt[1])),nd,cnt,ns)); cnt+=1
print('exp',exp,'found',tgt in dist,flush=True)
if tgt in dist:
    pts=[]; s=tgt
    while s is not None: pts.append(s); s=prev[s]
    pts.reverse()
    out=[pts[0]]
    for p in pts[1:]:
        if len(out)>=2 and (out[-1][0]-out[-2][0],out[-1][1]-out[-2][1])==(p[0]-out[-1][0],p[1]-out[-1][1]): out[-1]=p
        else: out.append(p)
    for a,c in zip(out,out[1:]):
        t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[1]/S),pcbnew.FromMM(a[0]/S))); t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(c[1]/S),pcbnew.FromMM(c[0]/S))); t.SetWidth(pcbnew.FromMM(0.15)); t.SetLayer(B); t.SetNet(net); b.Add(t)
    print('segments',len(out)-1)
    b.Save('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
