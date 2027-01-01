import pcbnew, math, heapq, numpy as np
F=pcbnew.F_Cu; B=pcbnew.B_Cu; G=0.05; S=20; N=1601
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
csi=['CSI_CK_P','CSI_CK_N','CSI_D2_P','CSI_D2_N','CSI_D1_P','CSI_D1_N']
NETS={nm:b.FindNet(nm) for nm in csi}
NETCODES={nm:NETS[nm].GetNetCode() for nm in csi}

PARTS=[]
def cap_obj(o,isB):
    bb=o.GetBoundingBox(); x0=pcbnew.ToMM(bb.GetX()); y0=pcbnew.ToMM(bb.GetY()); x1=x0+pcbnew.ToMM(bb.GetWidth()); y1=y0+pcbnew.ToMM(bb.GetHeight()); nc=o.GetNetCode() if o.GetNetCode()>0 else -1
    PARTS.append((x0,y0,x1,y1,nc,isB))
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH,pcbnew.PAD_ATTRIB_NPTH) or p.IsOnLayer(B): cap_obj(p,True)
for t in b.GetTracks():
    if t.GetNetname() in csi: continue
    if isinstance(t,pcbnew.PCB_VIA): cap_obj(t,True)
    elif t.GetLayer()==B: cap_obj(t,True)

for t in list(b.GetTracks()):
    if t.GetNetname() in csi: b.Remove(t)
def MM(x): return pcbnew.FromMM(x)
def add_track(n,L,x1,y1,x2,y2,w=0.15):
    t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(MM(x1),MM(y1))); t.SetEnd(pcbnew.VECTOR2I(MM(x2),MM(y2))); t.SetWidth(MM(w)); t.SetLayer(F if L==0 else B); t.SetNet(n); b.Add(t)
def add_via(n,x,y):
    v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(MM(x),MM(y))); v.SetWidth(MM(0.6)); v.SetDrill(MM(0.3)); v.SetLayerPair(F,B); v.SetNet(n); b.Add(v)
# J1 pads y and lane x (bottom pad innermost; top pad outermost)
j1={'CSI_CK_P':(20.5,2.4),'CSI_CK_N':(20.0,2.05),'CSI_D2_P':(19.0,1.7),'CSI_D2_N':(18.5,1.35),'CSI_D1_P':(17.5,1.0),'CSI_D1_N':(17.0,0.65)}
# via row diagonal y=28.0 + idx*0.35, x=6.0 - idx*0.9 where idx 0 is CK_P (innermost)
viaJ={}; viaU={}
for i,nm in enumerate(csi):
    n=NETS[nm]; y,lx=j1[nm]
    add_track(n,0,3.65,y,lx,y)
    vy=28.0+i*0.35; vx=8.8-i*0.9
    add_track(n,0,lx,y,lx,vy)
    add_track(n,0,lx,vy,vx,vy)
    add_track(n,0,vx,vy,vx,30.0)
    add_via(n,vx,30.0); viaJ[nm]=(vx,30.0)
# U6 bottoms
u6={'CSI_D2_P':(33.0,59.8),'CSI_D2_N':(34.0,59.8),'CSI_CK_P':(36.0,59.8),'CSI_CK_N':(37.0,59.8),'CSI_D1_P':(39.0,59.8),'CSI_D1_N':(40.0,59.8)}
for nm,(ux,uy) in u6.items():
    n=NETS[nm]; add_track(n,0,ux,58.0,ux,uy); add_via(n,ux,uy); viaU[nm]=(ux,uy)
# raster B obstacles
owner=np.zeros((N,N),np.int32)
def rect(x0,y0,x1,y1,val):
    a=max(0,int(math.floor(x0*S-1e-9))); c=min(N-1,int(math.ceil(x1*S+1e-9))); e=max(0,int(math.floor(y0*S-1e-9))); f=min(N-1,int(math.ceil(y1*S+1e-9)))
    if a>c or e>f: return
    sub=owner[e:f+1,a:c+1]; mm=sub==0; sub[mm]=val
for x0,y0,x1,y1,nc,isB in PARTS:
    if isB: rect(x0,y0,x1,y1,nc)
# border
for i in range(N):
    if i<12 or i>N-14: owner[:,i]=-1; owner[i,:]=-1
# mark all newly added CSI vias as B obstacles for other nets
for nm,(vx,vy) in viaJ.items():
    rect(vx-0.3,vy-0.3,vx+0.3,vy+0.3,NETCODES[nm])
for nm,(vx,vy) in viaU.items():
    rect(vx-0.3,vy-0.3,vx+0.3,vy+0.3,NETCODES[nm])
def dilate(mask,r):
    out=np.zeros_like(mask)
    for dy in range(-r,r+1):
        for dx in range(-r,r+1):
            if dx*dx+dy*dy>r*r: continue
            ys0=max(0,dy); ys1=min(N,N+dy); xs0=max(0,dx); xs1=min(N,N+dx)
            out[ys0:ys1,xs0:xs1] |= mask[ys0-dy:ys1-dy,xs0-dx:xs1-dx]
    return out
def pathB(nm):
    n=NETS[nm]; nc=NETCODES[nm]; bad=(owner!=0)&(owner!=nc); allow=~dilate(bad,6)
    sx,sy=viaJ[nm]; tx,ty=viaU[nm]; src=(int(round(sy*S)),int(round(sx*S))); tgt=(int(round(ty*S)),int(round(tx*S)))
    if not allow[src] or not allow[tgt]: return None,('end blocked',allow[src],allow[tgt])
    INF=1<<30; dist={src:0}; prev={}; h=[]; cnt=0; heapq.heappush(h,(12*(abs(src[0]-tgt[0])+abs(src[1]-tgt[1])),0,cnt,src)); expanded=0
    while h:
        f,d,_,s=heapq.heappop(h); expanded+=1
        if expanded>1500000: return None,('limit',expanded)
        if s==tgt: break
        if d!=dist.get(s): continue
        y,x=s
        for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)):
            ny,nx=y+dy,x+dx
            if ny<12 or nx<12 or ny>N-13 or nx>N-13 or not allow[ny,nx]: continue
            ns=(ny,nx); nd=d+10
            if nd<dist.get(ns,INF):
                dist[ns]=nd; prev[ns]=s; heapq.heappush(h,(nd+12*(abs(ny-tgt[0])+abs(nx-tgt[1])),nd,cnt,ns)); cnt+=1
    else: return None,('no path',expanded)
    if tgt not in dist: return None,('no path',expanded)
    pts=[]; s=tgt
    while s!=src: pts.append(s); s=prev[s]
    pts.append(src); pts.reverse()
    # compress
    out=[pts[0]]
    for p in pts[1:]:
        if len(out)>=2 and (out[-1][0]-out[-2][0],out[-1][1]-out[-2][1])==(p[0]-out[-1][0],p[1]-out[-1][1]): out[-1]=p
        else: out.append(p)
    return out,('ok',len(pts),expanded)
ok=0
for nm in csi:
    n=NETS[nm]; pts,info=pathB(nm)
    if not pts: print('FAIL',nm,info); continue
    for a,c in zip(pts,pts[1:]):
        x1,y1,x2,y2=a[1]/S,a[0]/S,c[1]/S,c[0]/S
        add_track(n,1,x1,y1,x2,y2)
        rect(min(x1,x2)-0.075,min(y1,y2)-0.075,max(x1,x2)+0.075,max(y1,y2)+0.075,NETCODES[nm])
    ok+=1; print('OK',nm,info)
b.Save('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); print('done',ok)
