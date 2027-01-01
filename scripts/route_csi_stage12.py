import pcbnew, math, heapq, numpy as np
F=pcbnew.F_Cu; B=pcbnew.B_Cu; G=0.05; S=20; N=1601
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
RIP={'CAM_RX_N','USB_DP','NRST_MCU','I2C_SCL_CM0','STROBE_SENSOR','CM0_RUN_PG','PG_5V','IGND','FSIN_SENSOR'}
CSI=['CSI_CK_P','CSI_CK_N','CSI_D2_P','CSI_D2_N','CSI_D1_P','CSI_D1_N']
NETS={n:b.FindNet(n) for n in CSI}; NC={n:NETS[n].GetNetCode() for n in CSI}
ownerF=np.zeros((N,N),np.int32); ownerB=np.zeros((N,N),np.int32); viaMask=np.zeros((N,N),bool)
def rect(arr,x0,y0,x1,y1,val):
    a=max(0,int(math.floor(x0*S-1e-9))); c=min(N-1,int(math.ceil(x1*S+1e-9))); e=max(0,int(math.floor(y0*S-1e-9))); f=min(N-1,int(math.ceil(y1*S+1e-9)))
    if a>c or e>f: return
    sub=arr[e:f+1,a:c+1]; sub[sub==0]=val
def mark_geom(layer,x0,y0,x1,y1,nc):
    rect(ownerF if layer==F else ownerB,x0,y0,x1,y1,nc)
def mark_via(x,y,nc):
    rect(ownerF,x-.3,y-.3,x+.3,y+.3,nc); rect(ownerB,x-.3,y-.3,x+.3,y+.3,nc); rect(viaMask,x-.02,y-.02,x+.02,y+.02,1)
# capture obstacles before any modification
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.GetNetname() in RIP or p.GetNetname() in CSI: continue
        bb=p.GetBoundingBox(); x0=pcbnew.ToMM(bb.GetX()); y0=pcbnew.ToMM(bb.GetY()); x1=x0+pcbnew.ToMM(bb.GetWidth()); y1=y0+pcbnew.ToMM(bb.GetHeight()); nc=p.GetNetCode() if p.GetNetCode()>0 else -1
        pth=p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH,pcbnew.PAD_ATTRIB_NPTH)
        if pth or p.IsOnLayer(F): mark_geom(F,x0,y0,x1,y1,nc)
        if pth or p.IsOnLayer(B): mark_geom(B,x0,y0,x1,y1,nc)
        if pth: rect(viaMask,x0-.5,y0-.5,x1+.5,y1+.5,1)
for t in b.GetTracks():
    if t.GetNetname() in RIP or t.GetNetname() in CSI: continue
    bb=t.GetBoundingBox(); x0=pcbnew.ToMM(bb.GetX()); y0=pcbnew.ToMM(bb.GetY()); x1=x0+pcbnew.ToMM(bb.GetWidth()); y1=y0+pcbnew.ToMM(bb.GetHeight()); nc=t.GetNetCode() if t.GetNetCode()>0 else -1
    if isinstance(t,pcbnew.PCB_VIA):
        mark_via(pcbnew.ToMM(t.GetPosition().x),pcbnew.ToMM(t.GetPosition().y),nc)
    else:
        mark_geom(t.GetLayer(),x0,y0,x1,y1,nc)
# border
for i in range(N):
    if i<12 or i>N-14: ownerF[:,i]=-1; ownerF[i,:]=-1; ownerB[:,i]=-1; ownerB[i,:]=-1
    if i<8 or i>N-9: viaMask[:,i]=1; viaMask[i,:]=1
# rip nets
rm=[t for t in list(b.GetTracks()) if t.GetNetname() in RIP]
for t in rm: b.Remove(t)
def MM(v): return pcbnew.FromMM(v)
def add_tr(n,L,x1,y1,x2,y2,w=0.15):
    t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(MM(x1),MM(y1))); t.SetEnd(pcbnew.VECTOR2I(MM(x2),MM(y2))); t.SetWidth(MM(w)); t.SetLayer(F if L==0 else B); t.SetNet(n); b.Add(t)
    nl=NC[n.GetNetname()] if n.GetNetname() in NC else n.GetNetCode()
    mark_geom(F if L==0 else B,min(x1,x2)-w/2,min(y1,y2)-w/2,max(x1,x2)+w/2,max(y1,y2)+w/2,nl)
def add_vi(n,x,y):
    v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(MM(x),MM(y))); v.SetWidth(MM(0.6)); v.SetDrill(MM(0.3)); v.SetLayerPair(F,B); v.SetNet(n); b.Add(v)
    mark_via(x,y,NC[n.GetNetname()] if n.GetNetname() in NC else n.GetNetCode())
# J1 fanout on F to single-row vias at y=30
j1={'CSI_CK_P':(20.5,2.4),'CSI_CK_N':(20.0,2.05),'CSI_D2_P':(19.0,1.7),'CSI_D2_N':(18.5,1.35),'CSI_D1_P':(17.5,1.0),'CSI_D1_N':(17.0,0.65)}
viaJ={}
for i,nm in enumerate(CSI):
    n=NETS[nm]; y,lx=j1[nm]; vy=28.0+i*0.35; vx=8.8-i*0.9
    add_tr(n,0,3.65,y,lx,y); add_tr(n,0,lx,y,lx,vy); add_tr(n,0,lx,vy,vx,vy); add_tr(n,0,vx,vy,vx,30.0); add_vi(n,vx,30.0); viaJ[nm]=(vx,30.0)
u6={'CSI_D2_P':(33.0,59.8),'CSI_D2_N':(34.0,59.8),'CSI_CK_P':(36.0,59.8),'CSI_CK_N':(37.0,59.8),'CSI_D1_P':(39.0,59.8),'CSI_D1_N':(40.0,59.8)}
viaU={}
for nm in CSI:
    n=NETS[nm]; ux,uy=u6[nm]; add_tr(n,0,ux,58.0,ux,uy); add_vi(n,ux,uy); viaU[nm]=(ux,uy)
def dilate(mask,r):
    out=np.zeros_like(mask)
    for dy in range(-r,r+1):
        for dx in range(-r,r+1):
            if dx*dx+dy*dy>r*r: continue
            ys0=max(0,dy); ys1=min(N,N+dy); xs0=max(0,dx); xs1=min(N,N+dx)
            out[ys0:ys1,xs0:xs1] |= mask[ys0-dy:ys1-dy,xs0-dx:xs1-dx]
    return out
def astar(nm):
    nc=NC[nm]; badF=(ownerF!=0)&(ownerF!=nc); badB=(ownerB!=0)&(ownerB!=nc)
    allowF=~dilate(badF,6); allowB=~dilate(badB,6)
    allowVia=~(dilate(badF|badB,10)|dilate(viaMask,16)|(ownerF==-1)&(ownerB==-1))
    sx,sy=viaJ[nm]; tx,ty=viaU[nm]; src=(0,int(round(sy*S)),int(round(sx*S))); tgt=(0,int(round(ty*S)),int(round(tx*S)))
    # use B start/target primarily if directly allowed
    for L in (1,0):
        if (allowB if L else allowF)[src[1],src[2]]: src=(L,src[1],src[2]); break
    for L in (1,0):
        if (allowB if L else allowF)[tgt[1],tgt[2]]: tgt=(L,tgt[1],tgt[2]); break
    if not allowVia[src[1],src[2]] and src[0]==0: pass
    tx2,ty2=tgt[2],tgt[1]
    INF=1<<30; dist={src:0}; prev={src:None}; h=[]; cnt=0; heapq.heappush(h,(12*(abs(src[1]-ty2)+abs(src[2]-tx2)),0,cnt,src)); expanded=0
    while h:
        f,d,_,s=heapq.heappop(h); expanded+=1
        if expanded>2500000: return None,('limit',expanded)
        if d!=dist.get(s): continue
        L,y,x=s
        if (y,x)==(ty2,tx2) and ((allowF if L==0 else allowB)[y,x]): return reconstruct(prev,s),('ok',expanded)
        allow=allowF if L==0 else allowB
        for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)):
            ny,nx=y+dy,x+dx
            if ny<12 or nx<12 or ny>N-13 or nx>N-13 or not allow[ny,nx]: continue
            ns=(L,ny,nx); nd=d+10
            if nd<dist.get(ns,INF):
                dist[ns]=nd; prev[ns]=s; heapq.heappush(h,(nd+12*(abs(ny-ty2)+abs(nx-tx2)),nd,cnt,ns)); cnt+=1
        if allowVia[y,x]:
            L2=1-L
            if (allowF if L2==0 else allowB)[y,x]:
                ns=(L2,y,x); nd=d+40
                if nd<dist.get(ns,INF):
                    dist[ns]=nd; prev[ns]=s; heapq.heappush(h,(nd+12*(abs(y-ty2)+abs(x-tx2)),nd,cnt,ns)); cnt+=1
    return None,('no path',expanded)
def reconstruct(prev,s):
    pts=[]; cur=s
    while cur is not None: pts.append(cur); cur=prev[cur]
    pts.reverse(); return pts
def commit(nm,pts):
    n=NETS[nm]; nc=NC[nm]
    segs=[]; cur=None
    for L,gy,gx in pts:
        if cur is None or cur[0]!=L:
            if cur: segs.append(cur)
            cur=[L,[(gy/S,gx/S)]]
        else: cur[1].append((gy/S,gx/S))
    if cur: segs.append(cur)
    for si,(L,pts2) in enumerate(segs):
        xy=pts2
        if si==0:
            p0=(round(viaJ[nm][0],2),round(viaJ[nm][1],2))
            if (round(xy[0][1],2),round(xy[0][0],2))!=p0: xy=[(p0[1],p0[0])]+xy
        if si==len(segs)-1:
            p1=(round(viaU[nm][0],2),round(viaU[nm][1],2))
            if (round(xy[-1][1],2),round(xy[-1][0],2))!=p1: xy=xy+[(p1[1],p1[0])]
        out=[xy[0]]
        for p in xy[1:]:
            if len(out)>=2 and abs((out[-1][1]-out[-2][1])*(p[0]-out[-1][0])-(out[-1][0]-out[-2][0])*(p[1]-out[-1][1]))<1e-9: out[-1]=p
            else: out.append(p)
        for a,c in zip(out,out[1:]): add_tr(n,L,a[1],a[0],c[1],c[0])
        if si < len(segs)-1:
            add_vi(n,segs[si][1][-1][1],segs[si][1][-1][0])
# order: choose by distance / pair; route all
order=['CSI_D2_P','CSI_D2_N','CSI_CK_P','CSI_CK_N','CSI_D1_P','CSI_D1_N']
ok=0
for nm in order:
    pts,info=astar(nm)
    if not pts: print('FAIL',nm,info,flush=True); continue
    # count layers
    layers=set(p[0] for p in pts); commit(nm,pts); ok+=1; print('OK',nm,info,'layers',layers,flush=True)
b.Save('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); print('done',ok,'of',len(order))
