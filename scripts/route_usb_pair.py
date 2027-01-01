import pcbnew, math, heapq, numpy as np
F=pcbnew.F_Cu; B=pcbnew.B_Cu; G=0.05; S=20; N=1601
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
RIP={'USB_DP','USB_DN','USB_CC1','USB_CC2'}
ADD=['USB_DP','USB_DN']
NETS={n:b.FindNet(n) for n in ADD}; NC={n:NETS[n].GetNetCode() for n in ADD}
ownerF=np.zeros((N,N),np.int32); ownerB=np.zeros((N,N),np.int32); viaMask=np.zeros((N,N),bool)
def rect(arr,x0,y0,x1,y1,val):
    a=max(0,int(math.floor(x0*S-1e-9))); c=min(N-1,int(math.ceil(x1*S+1e-9))); e=max(0,int(math.floor(y0*S-1e-9))); f=min(N-1,int(math.ceil(y1*S+1e-9)))
    if a>c or e>f: return
    sub=arr[e:f+1,a:c+1]; sub[sub==0]=val
def mark_geom(L,x0,y0,x1,y1,nc): rect(ownerF if L==F else ownerB,x0,y0,x1,y1,nc)
def mark_via(x,y,nc): rect(ownerF,x-.3,y-.3,x+.3,y+.3,nc); rect(ownerB,x-.3,y-.3,x+.3,y+.3,nc); rect(viaMask,x-.02,y-.02,x+.02,y+.02,1)
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.GetNetname() in RIP: continue
        bb=p.GetBoundingBox(); x0=pcbnew.ToMM(bb.GetX()); y0=pcbnew.ToMM(bb.GetY()); x1=x0+pcbnew.ToMM(bb.GetWidth()); y1=y0+pcbnew.ToMM(bb.GetHeight()); nc=p.GetNetCode() if p.GetNetCode()>0 else -1
        pth=p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH,pcbnew.PAD_ATTRIB_NPTH)
        if pth or p.IsOnLayer(F): mark_geom(F,x0,y0,x1,y1,nc)
        if pth or p.IsOnLayer(B): mark_geom(B,x0,y0,x1,y1,nc)
        if pth: rect(viaMask,x0-.5,y0-.5,x1+.5,y1+.5,1)
for t in b.GetTracks():
    if t.GetNetname() in RIP: continue
    bb=t.GetBoundingBox(); x0=pcbnew.ToMM(bb.GetX()); y0=pcbnew.ToMM(bb.GetY()); x1=x0+pcbnew.ToMM(bb.GetWidth()); y1=y0+pcbnew.ToMM(bb.GetHeight()); nc=t.GetNetCode() if t.GetNetCode()>0 else -1
    if isinstance(t,pcbnew.PCB_VIA): mark_via(pcbnew.ToMM(t.GetPosition().x),pcbnew.ToMM(t.GetPosition().y),nc)
    else: mark_geom(t.GetLayer(),x0,y0,x1,y1,nc)
for i in range(N):
    if i<12 or i>N-14: ownerF[:,i]=-1; ownerF[i,:]=-1; ownerB[:,i]=-1; ownerB[i,:]=-1
    if i<8 or i>N-9: viaMask[:,i]=1; viaMask[i,:]=1
for t in list(b.GetTracks()):
    if t.GetNetname() in RIP: b.Remove(t)
def MM(v): return pcbnew.FromMM(v)
def add_tr(nm,L,x1,y1,x2,y2,w=0.15):
    n=NETS[nm]; nc=NC[nm]; t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(MM(x1),MM(y1))); t.SetEnd(pcbnew.VECTOR2I(MM(x2),MM(y2))); t.SetWidth(MM(w)); t.SetLayer(F if L==0 else B); t.SetNet(n); b.Add(t)
    mark_geom(F if L==0 else B,min(x1,x2)-w/2,min(y1,y2)-w/2,max(x1,x2)+w/2,max(y1,y2)+w/2,nc)
def add_vi(nm,x,y):
    n=NETS[nm]; nc=NC[nm]; v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(MM(x),MM(y))); v.SetWidth(MM(0.6)); v.SetDrill(MM(0.3)); v.SetLayerPair(F,B); v.SetNet(n); b.Add(v); mark_via(x,y,nc)
# J2 pads: DP B6 39.25, DN A7 39.75, DP A6 40.25, DN B7 40.75; target widened x 38.6,39.5,40.4,41.3; via y=74.8
padlist=[('USB_DP',39.25,38.6),('USB_DN',39.75,39.5),('USB_DP',40.25,40.4),('USB_DN',40.75,41.3)]
for nm,px,tx in padlist:
    add_tr(nm,0,px,78.75,px,77.25)
    add_tr(nm,0,px,77.25,tx,75.90)
    add_tr(nm,0,tx,75.90,tx,74.80)
    add_vi(nm,tx,74.80)
# F tie for DN pair (vias x39.5 & 41.3) at y73.2
add_tr('USB_DN',0,39.5,74.8,39.5,73.2); add_tr('USB_DN',0,39.5,73.2,41.3,73.2); add_tr('USB_DN',0,41.3,73.2,41.3,74.8)
# U6 stubs/vias
add_tr('USB_DN',0,19.0,58.0,19.0,59.8); add_vi('USB_DN',19.0,59.8)
add_tr('USB_DP',0,20.0,58.0,20.0,59.8); add_vi('USB_DP',20.0,59.8)
# B-only A* from J2 launch via to U6 via; DP launch 40.4, DN launch 39.5
def dilate(mask,r):
    out=np.zeros_like(mask)
    for dy in range(-r,r+1):
        for dx in range(-r,r+1):
            if dx*dx+dy*dy>r*r: continue
            ys0=max(0,dy); ys1=min(N,N+dy); xs0=max(0,dx); xs1=min(N,N+dx)
            out[ys0:ys1,xs0:xs1] |= mask[ys0-dy:ys1-dy,xs0-dx:xs1-dx]
    return out
def astarB(nm,sx,sy,tx,ty):
    nc=NC[nm]; bad=(ownerB!=0)&(ownerB!=nc); allow=~dilate(bad,6)
    src=(int(round(sy*S)),int(round(sx*S))); tgt=(int(round(ty*S)),int(round(tx*S)))
    if not allow[src] or not allow[tgt]: return None,('blocked',allow[src],allow[tgt])
    INF=1<<30; dist={src:0}; prev={src:None}; h=[]; cnt=0; heapq.heappush(h,(20*(abs(src[0]-tgt[0])+abs(src[1]-tgt[1])),0,cnt,src)); exp=0
    while h:
        f,d,_,s=heapq.heappop(h); exp+=1
        if exp>2000000: return None,('limit',exp)
        if d!=dist.get(s): continue
        if s==tgt: break
        y,x=s
        for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)):
            ny,nx=y+dy,x+dx
            if ny<12 or nx<12 or ny>N-13 or nx>N-13 or not allow[ny,nx]: continue
            ns=(ny,nx); nd=d+10
            if nd<dist.get(ns,INF):
                dist[ns]=nd; prev[ns]=s; heapq.heappush(h,(nd+20*(abs(ny-tgt[0])+abs(nx-tgt[1])),nd,cnt,ns)); cnt+=1
    if tgt not in dist: return None,('no path',exp)
    pts=[]; s=tgt
    while s is not None: pts.append(s); s=prev[s]
    pts.reverse(); return pts,('ok',exp)
for nm,sx,sy,tx,ty in [('USB_DP',40.4,74.8,20.0,59.8),('USB_DN',39.5,74.8,19.0,59.8)]:
    pts,info=astarB(nm,sx,sy,tx,ty)
    if not pts: print('FAIL',nm,info,flush=True); continue
    out=[pts[0]]
    for p in pts[1:]:
        if len(out)>=2 and (out[-1][0]-out[-2][0],out[-1][1]-out[-2][1])==(p[0]-out[-1][0],p[1]-out[-1][1]): out[-1]=p
        else: out.append(p)
    for a,c in zip(out,out[1:]): add_tr(nm,1,a[1]/S,a[0]/S,c[1]/S,c[0]/S)
    print('OK',nm,info,'segs',len(out)-1,flush=True)
b.Save('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); print('saved')
