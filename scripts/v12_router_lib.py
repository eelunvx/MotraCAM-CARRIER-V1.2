import pcbnew, numpy as np, math, heapq, time
F=pcbnew.F_Cu; B=pcbnew.B_Cu
S=10; NX=901; NY=801
TRACK_MARGIN=0.28
VIA_CLEAR=0.55
VIA_NOPAD=0.32
EDGE_TRACK=0.65
EDGE_VIA=0.85
SENT=-1

class Router:
    def __init__(self, b, margin=TRACK_MARGIN):
        self.b=b
        self.margin=margin
        self.blkF=np.zeros((NY,NX),np.int32)
        self.blkB=np.zeros((NY,NX),np.int32)
        self.viaOwner=np.zeros((NY,NX),np.int32)
        self.viaNoPad=np.zeros((NY,NX),bool)
        self.refs={}
        # edge keepout
        m=EDGE_TRACK
        for arr in (self.blkF,self.blkB):
            arr[:int(m*S),:]=-1; arr[NY-int(m*S):,:]=-1
            arr[:,:int(m*S)]=-1; arr[:,NX-int(m*S):]=-1
        mv=EDGE_VIA
        self.viaOwner[:int(mv*S),:]=-1; self.viaOwner[NY-int(mv*S):,:]=-1
        self.viaOwner[:,:int(mv*S)]=-1; self.viaOwner[:,NX-int(mv*S):]=-1
        self._init_pads()
        self._init_keepouts()
        for t in b.GetTracks():
            self.mark_track(t)
    def _mark_owner(self, arr, x0,y0,x1,y1, m, val):
        a=max(0,int(math.ceil((x0-m)*S-1e-9))); c=min(NX-1,int(math.floor((x1+m)*S+1e-9)))
        e=max(0,int(math.ceil((y0-m)*S-1e-9))); f=min(NY-1,int(math.floor((y1+m)*S+1e-9)))
        if a>c or e>f: return
        sub=arr[e:f+1,a:c+1]
        if val==-1:
            sub[:]=-1; return
        # mark cells owned by other nets as conflict, free/own as val
        conf=(sub!=0)&(sub!=val)
        fre=(sub==0)|(sub==val)
        sub[conf]=-1
        sub[fre]=val
    def _fill_bool(self, arr, x0,y0,x1,y1,m):
        a=max(0,int(math.ceil((x0-m)*S-1e-9))); c=min(NX-1,int(math.floor((x1+m)*S+1e-9)))
        e=max(0,int(math.ceil((y0-m)*S-1e-9))); f=min(NY-1,int(math.floor((y1+m)*S+1e-9)))
        if a<=c and e<=f: arr[e:f+1,a:c+1]=True
    def _mark_disk(self, arr,x,y,r,val,boolarr=False):
        a=max(0,int(math.floor((x-r)*S))); c=min(NX-1,int(math.ceil((x+r)*S)))
        e=max(0,int(math.floor((y-r)*S))); f=min(NY-1,int(math.ceil((y+r)*S)))
        if a>c or e>f: return
        yy,xx=np.ogrid[e:f+1,a:c+1]
        mask=(xx/S-x)**2+(yy/S-y)**2 <= r*r+1e-9
        sub=arr[e:f+1,a:c+1]
        if boolarr:
            sub[mask]=True
        else:
            vals=sub[mask]
            if val==-1:
                sub[mask]=-1
            else:
                vals[(vals!=0)&(vals!=val)]=-1
                vals[(vals==0)|(vals==val)]=val
                sub[mask]=vals
    def _init_pads(self):
        for fp in self.b.GetFootprints():
            for p in fp.Pads():
                bb=p.GetBoundingBox()
                x0=pcbnew.ToMM(bb.GetLeft()); y0=pcbnew.ToMM(bb.GetTop())
                x1=pcbnew.ToMM(bb.GetRight()); y1=pcbnew.ToMM(bb.GetBottom())
                nc=p.GetNetCode() if p.GetNetCode()>0 else SENT
                pth=p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH,pcbnew.PAD_ATTRIB_NPTH)
                is_npth=p.GetAttribute()==pcbnew.PAD_ATTRIB_NPTH
                mp=0.45 if is_npth else self.margin
                if pth or p.IsOnLayer(F):
                    self._mark_owner(self.blkF,x0,y0,x1,y1,mp,nc)
                if pth or p.IsOnLayer(B):
                    self._mark_owner(self.blkB,x0,y0,x1,y1,mp,nc)
                self._mark_owner(self.viaOwner,x0,y0,x1,y1,VIA_CLEAR,nc)
                self._fill_bool(self.viaNoPad,x0,y0,x1,y1,VIA_NOPAD)
    def _init_keepouts(self):
        for fp in self.b.GetFootprints():
            for z in list(fp.Zones()):
                if not z.GetIsRuleArea(): continue
                bb=z.GetBoundingBox(); x0=pcbnew.ToMM(bb.GetLeft()); y0=pcbnew.ToMM(bb.GetTop())
                x1=pcbnew.ToMM(bb.GetRight()); y1=pcbnew.ToMM(bb.GetBottom())
                if z.IsOnLayer(F): self._mark_owner(self.blkF,x0,y0,x1,y1,0.25,-1)
                if z.IsOnLayer(B): self._mark_owner(self.blkB,x0,y0,x1,y1,0.25,-1)
                if z.GetDoNotAllowVias():
                    self._mark_owner(self.viaOwner,x0,y0,x1,y1,VIA_CLEAR,-1)
                    self._fill_bool(self.viaNoPad,x0,y0,x1,y1,0.25)
    def _mark_segment(self,arr,ax,ay,bx,by,hw,m,val):
        dx=bx-ax; dy=by-ay; L2=dx*dx+dy*dy
        x0=min(ax,bx)-(hw+m); x1=max(ax,bx)+(hw+m)
        y0=min(ay,by)-(hw+m); y1=max(ay,by)+(hw+m)
        a=max(0,int(math.floor(x0*S))); c=min(NX-1,int(math.ceil(x1*S)))
        e=max(0,int(math.floor(y0*S))); f=min(NY-1,int(math.ceil(y1*S)))
        if a>c or e>f: return
        yy,xx=np.ogrid[e:f+1,a:c+1]
        gx=xx/S; gy=yy/S
        if L2<1e-12:
            t=np.zeros_like(gx,dtype=float)
        else:
            t=np.clip(((gx-ax)*dx+(gy-ay)*dy)/L2,0.0,1.0)
        px=ax+t*dx; py=ay+t*dy
        mask=((gx-px)**2+(gy-py)**2) <= (hw+m)**2+1e-9
        sub=arr[e:f+1,a:c+1]
        if val==-1:
            sub[mask]=-1
        else:
            vals=sub[mask]
            vals[(vals!=0)&(vals!=val)]=-1
            vals[(vals==0)|(vals==val)]=val
            sub[mask]=vals
    def mark_track(self,t):
        if isinstance(t,pcbnew.PCB_VIA):
            x=pcbnew.ToMM(t.GetPosition().x); y=pcbnew.ToMM(t.GetPosition().y)
            nc=t.GetNetCode()
            self._mark_disk(self.blkF,x,y,0.30+self.margin+0.02,nc)
            self._mark_disk(self.blkB,x,y,0.30+self.margin+0.02,nc)
            self._mark_disk(self.viaOwner,x,y,VIA_CLEAR,nc)
            self._mark_disk(self.viaNoPad,x,y,0.80,True,boolarr=True)
        else:
            ax=pcbnew.ToMM(t.GetStart().x); ay=pcbnew.ToMM(t.GetStart().y)
            bx=pcbnew.ToMM(t.GetEnd().x); by=pcbnew.ToMM(t.GetEnd().y)
            hw=pcbnew.ToMM(t.GetWidth())/2.0
            nc=t.GetNetCode(); m=self.margin
            if t.GetLayer()==F: self._mark_segment(self.blkF,ax,ay,bx,by,hw,m,nc)
            elif t.GetLayer()==B: self._mark_segment(self.blkB,ax,ay,bx,by,hw,m,nc)
            self._mark_segment(self.viaOwner,ax,ay,bx,by,hw,VIA_CLEAR,nc)
    def cells_for_pad(self,p, allowF, allowB):
        bb=p.GetBoundingBox()
        x0=pcbnew.ToMM(bb.GetLeft()); y0=pcbnew.ToMM(bb.GetTop())
        x1=pcbnew.ToMM(bb.GetRight()); y1=pcbnew.ToMM(bb.GetBottom())
        pth=p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH,pcbnew.PAD_ATTRIB_NPTH)
        nc=p.GetNetCode() if p.GetNetCode()>0 else SENT
        a=max(int(math.ceil((x0+0.02)*S-1e-6)), int(EDGE_TRACK*S))
        c=min(int(math.floor((x1-0.02)*S+1e-6)), NX-1-int(EDGE_TRACK*S))
        e=max(int(math.ceil((y0+0.02)*S-1e-6)), int(EDGE_TRACK*S))
        f=min(int(math.floor((y1-0.02)*S+1e-6)), NY-1-int(EDGE_TRACK*S))
        out=[]
        if a>c: a=c=int(round(pcbnew.ToMM(p.GetPosition().x)*S))
        if e>f: e=f=int(round(pcbnew.ToMM(p.GetPosition().y)*S))
        for gy in range(e,f+1):
            for gx in range(a,c+1):
                if allowF[gy,gx] and (p.IsOnLayer(F) or pth): out.append((0,gy,gx))
                if pth and allowB[gy,gx]: out.append((1,gy,gx))
        if not out:
            gx=int(round(pcbnew.ToMM(p.GetPosition().x)*S)); gy=int(round(pcbnew.ToMM(p.GetPosition().y)*S))
            gx=max(1,min(NX-2,gx)); gy=max(1,min(NY-2,gy))
            out=[(0,gy,gx)]
        return out
    def allow_masks(self,nc):
        allowF=(self.blkF!=SENT)&((self.blkF==0)|(self.blkF==nc))
        allowB=(self.blkB!=SENT)&((self.blkB==0)|(self.blkB==nc))
        allowVia=(self.viaOwner!=SENT)&((self.viaOwner==0)|(self.viaOwner==nc))&(~self.viaNoPad)
        return allowF,allowB,allowVia
    def astar(self,nc,srcs,tgts,allowF,allowB,allowVia,prefer_layer=None,via_cost=55.0,max_expand=1500000):
        tset=set(tgts); tF=set((y,x) for L,y,x in tgts if L==0); tB=set((y,x) for L,y,x in tgts if L==1)
        # heuristic bbox center
        tx=sum(x for L,y,x in tgts)/len(tgts); ty=sum(y for L,y,x in tgts)/len(tgts)
        def h(x,y): return (abs(x-tx)+abs(y-ty))*10.0
        INF=1e30; dist={}; prev={}; heap=[]; cnt=0; exp=0
        for L,y,x in srcs:
            if L==0 and not allowF[y,x]: continue
            if L==1 and not allowB[y,x]: continue
            s=(L,y,x); dist[s]=0.0; prev[s]=None
            heapq.heappush(heap,(h(x,y),0.0,cnt,s)); cnt+=1
        dirs=[(0,1,10),(0,-1,10),(1,0,10),(-1,0,10),(1,1,14),(-1,1,14),(1,-1,14),(-1,-1,14)]
        found=None
        while heap:
            f,g,cnt0,s=heapq.heappop(heap)
            if g!=dist.get(s): continue
            exp+=1
            if exp>max_expand: return None
            L,y,x=s
            if s in tset:
                found=s; break
            allow=allowF if L==0 else allowB
            layer_pen=0.0 if prefer_layer is None else (0.0 if L==prefer_layer else 0.5)
            for dy,dx,cost in dirs:
                ny=y+dy; nx=x+dx
                if ny<1 or nx<1 or ny>=NY-1 or nx>=NX-1: continue
                if not allow[ny,nx]: continue
                if dy and dx:
                    # prevent corner cutting
                    if not allow[y,nx] or not allow[ny,x]: continue
                nd=g + cost*(1.0+layer_pen)
                ns=(L,ny,nx)
                if nd<dist.get(ns,INF):
                    dist[ns]=nd; prev[ns]=s
                    heapq.heappush(heap,(nd+h(nx,ny),nd,cnt,ns)); cnt+=1
            if allowVia[y,x]:
                L2=1-L
                if (allowF if L2==0 else allowB)[y,x]:
                    ns=(L2,y,x); nd=g+via_cost
                    if nd<dist.get(ns,INF):
                        dist[ns]=nd; prev[ns]=s
                        heapq.heappush(heap,(nd+h(x,y),nd,cnt,ns)); cnt+=1
        if found is None: return None
        path=[]; s=found
        while s is not None:
            path.append(s); s=prev[s]
        path.reverse(); return path
    def compress(self,pts):
        # pts list (x,y) floats; remove duplicates then merge collinear same direction
        q=[]
        for p in pts:
            if not q or abs(p[0]-q[-1][0])>1e-7 or abs(p[1]-q[-1][1])>1e-7: q.append(p)
        if len(q)<=2: return q
        out=[q[0]]; prevdir=None
        for i in range(1,len(q)):
            dx=q[i][0]-q[i-1][0]; dy=q[i][1]-q[i-1][1]
            L=math.hypot(dx,dy)
            if L<1e-9: continue
            d=(round(dx/L,5),round(dy/L,5))
            if prevdir is not None and d==prevdir:
                out[-1]=q[i]
            else:
                out.append(q[i]); prevdir=d
        return out
    def add_track(self,net,layer,a,c,width):
        if abs(a[0]-c[0])<1e-6 and abs(a[1]-c[1])<1e-6: return None
        t=pcbnew.PCB_TRACK(self.b)
        t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[0]),pcbnew.FromMM(a[1])))
        t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(c[0]),pcbnew.FromMM(c[1])))
        t.SetWidth(pcbnew.FromMM(width)); t.SetLayer(layer); t.SetNet(net); self.b.Add(t)
        self.mark_track(t); return t
    def add_via(self,net,x,y,d=0.6,drill=0.3):
        v=pcbnew.PCB_VIA(self.b)
        v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(float(x)),pcbnew.FromMM(float(y))))
        v.SetWidth(pcbnew.FromMM(d)); v.SetDrill(pcbnew.FromMM(drill)); v.SetNet(net)
        self.b.Add(v); self.mark_track(v); return v
    def commit_path(self,net,path,p_start,p_end,width=0.15,start_layer=None,end_layer=None):
        # group by layer; prepend/append pad center on the segment's layer if matching pad layer
        segs=[]; cur=None
        for L,gy,gx in path:
            if cur is None or cur[0]!=L:
                if cur: segs.append(cur)
                cur=[L,[(gx/S,gy/S)]]
            else: cur[1].append((gx/S,gy/S))
        if cur: segs.append(cur)
        for si,(L,pts) in enumerate(segs):
            xy=list(pts)
            if si==0 and start_layer is not None and L==start_layer:
                # prepend actual pad center if close enough
                pc=(pcbnew.ToMM(p_start.GetPosition().x),pcbnew.ToMM(p_start.GetPosition().y))
                if abs(pc[0]-xy[0][0])+abs(pc[1]-xy[0][1])<3.0: xy=[pc]+xy
            if si==len(segs)-1 and end_layer is not None and L==end_layer:
                pc=(pcbnew.ToMM(p_end.GetPosition().x),pcbnew.ToMM(p_end.GetPosition().y))
                if abs(pc[0]-xy[-1][0])+abs(pc[1]-xy[-1][1])<3.0: xy=xy+[pc]
            cc=self.compress(xy)
            layer=F if L==0 else B
            for a,c in zip(cc,cc[1:]): self.add_track(net,layer,a,c,width)
        # vias at layer transitions
        for s1,s2 in zip(segs,segs[1:]):
            gx,gy=s1[1][-1]; self.add_via(net,gx,gy)
        return len(segs)
    def route_pair(self,net,p1,p2,width=0.15,prefer_layer=None,via_cost=55.0):
        nc=net.GetNetCode()
        allowF,allowB,allowVia=self.allow_masks(nc)
        srcs=self.cells_for_pad(p1,allowF,allowB); tgts=self.cells_for_pad(p2,allowF,allowB)
        path=self.astar(nc,srcs,tgts,allowF,allowB,allowVia,prefer_layer=prefer_layer,via_cost=via_cost)
        if path is None: return False
        # start/end pad may be PTH: choose end layer equal path end
        sl=path[0][0]; el=path[-1][0]
        self.commit_path(net,path,p1,p2,width=width,start_layer=sl,end_layer=el)
        return True
    def route_to_via_box(self,net,p,box,width=0.3,prefer_layer=None):
        nc=net.GetNetCode(); allowF,allowB,allowVia=self.allow_masks(nc)
        srcs=self.cells_for_pad(p,allowF,allowB)
        x0,y0,x1,y1=box
        a=max(1,int(math.ceil(x0*S))); c=min(NX-2,int(math.floor(x1*S)))
        e=max(1,int(math.ceil(y0*S))); f=min(NY-2,int(math.floor(y1*S)))
        if a>c or e>f: return False
        ys,xs=np.nonzero(allowVia[e:f+1,a:c+1])
        cand=[]
        px=pcbnew.ToMM(p.GetPosition().x); py=pcbnew.ToMM(p.GetPosition().y)
        for yy,xx in zip(ys,xs):
            gy=yy+e; gx=xx+a; d=(gx/S-px)**2+(gy/S-py)**2
            cand.append((d,gy,gx))
        cand.sort()
        for d,gy,gx in cand[:200]:
            path=self.astar(nc,srcs,[(0,gy,gx)],allowF,allowB,allowVia,prefer_layer=prefer_layer,via_cost=55.0)
            if path is not None:
                sl=path[0][0]; el=path[-1][0]
                self.commit_path(net,path,p,p,width=width,start_layer=sl,end_layer=el)
                if not (len(path)>=2 and path[-2][0]!=path[-1][0]):
                    self.add_via(net,gx/S,gy/S)
                return True
        return False
    def nearest_via_path(self,p,net,width=0.25,max_radius=8.0,bbox=None):
        # BFS/Dijkstra on F cells to nearest cell where via allowed; pad is SMD GND
        nc=net.GetNetCode(); allowF,allowB,allowVia=self.allow_masks(nc)
        srcs=self.cells_for_pad(p,allowF,allowB); srcs=[s for s in srcs if s[0]==0]
        if not srcs: return None
        # dijkstra with cost; target any cell allowVia; restrict expanded radius around pad
        cx=pcbnew.ToMM(p.GetPosition().x); cy=pcbnew.ToMM(p.GetPosition().y)
        INF=1e30; dist={}; prev={}; heap=[]; cnt=0
        for L,y,x in srcs:
            s=(y,x); dist[s]=0.0; prev[s]=None; heapq.heappush(heap,(0.0,cnt,s)); cnt+=1
        dirs=[(0,1,10),(0,-1,10),(1,0,10),(-1,0,10),(1,1,14),(-1,1,14),(1,-1,14),(-1,-1,14)]
        found=None; exp=0
        while heap:
            g,cnt0,s=heapq.heappop(heap)
            if g!=dist.get(s): continue
            y,x=s; exp+=1
            if exp>250000: break
            if allowVia[y,x] and not (abs(x/S-cx)<0.3 and abs(y/S-cy)<0.3):
                if bbox is None or (bbox[0]<=x/S<=bbox[2] and bbox[1]<=y/S<=bbox[3]):
                    found=(y,x); break
            if abs(x/S-cx)>max_radius or abs(y/S-cy)>max_radius: continue
            for dy,dx,cost in dirs:
                ny=y+dy; nx=x+dx
                if ny<1 or nx<1 or ny>=NY-1 or nx>=NX-1 or not allowF[ny,nx]: continue
                if dy and dx and (not allowF[y,nx] or not allowF[ny,x]): continue
                nd=g+cost
                ns=(ny,nx)
                if nd<dist.get(ns,INF):
                    dist[ns]=nd; prev[ns]=s; heapq.heappush(heap,(nd,cnt,ns)); cnt+=1
        if found is None: return None
        path=[]; s=found
        while s is not None:
            path.append(s); s=prev[s]
        path.reverse()
        return path
