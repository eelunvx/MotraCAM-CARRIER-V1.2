import pcbnew, collections, json, math, sys
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); mm=pcbnew.ToMM
want=set(sys.argv[1:] or ['USB_VBUS','COMP_BUCK','CAM_GPIO','3V3_SENSOR','20V_IR','NRST_MCU','5V_BUCK','CM0_1V8','CM0_nRPIBOOT','FSIN_SENSOR','UART_MCU_RX','PORT_VCC_RAW','GND'])
for net in want:
    pads=[]; objs=[]
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if p.GetNetname()!=net: continue
            bb=p.GetBoundingBox()
            pads.append({'id':fp.GetReference()+'.'+p.GetNumber(),'x':mm(p.GetPosition().x),'y':mm(p.GetPosition().y),'bb':(mm(bb.GetX()),mm(bb.GetY()),mm(bb.GetX()+bb.GetWidth()),mm(bb.GetY()+bb.GetHeight())),'attr':p.GetAttribute()})
    for t in b.GetTracks():
        if t.GetNetname()!=net: continue
        if isinstance(t,pcbnew.PCB_VIA):
            x=mm(t.GetPosition().x); y=mm(t.GetPosition().y)
            objs.append({'kind':'via','x':x,'y':y,'pts':[(x,y)],'layer':'V','w':mm(t.GetWidth())})
        else:
            a=t.GetStart(); c=t.GetEnd(); p1=(mm(a.x),mm(a.y)); p2=(mm(c.x),mm(c.y))
            objs.append({'kind':'tr','pts':[p1,p2],'layer':'F' if t.GetLayer()==pcbnew.F_Cu else 'B','w':mm(t.GetWidth())})
    # nodes: pads then objs; union by proximity
    n=len(pads)+len(objs); par=list(range(n))
    def find(a):
        while par[a]!=a:
            par[a]=par[par[a]]; a=par[a]
        return a
    def uni(a,c):
        ra,rc=find(a),find(c)
        if ra!=rc: par[rc]=ra
    def pt_in_bb(x,y,bb,tol=0.02): return bb[0]-tol<=x<=bb[2]+tol and bb[1]-tol<=y<=bb[3]+tol
    def near_seg(x,y,o,tol=0.1):
        (x1,y1),(x2,y2)=o['pts'][0],o['pts'][-1]
        if o['kind']=='via': return math.hypot(x-x1,y-y1)<=tol+0.3
        dx=x2-x1; dy=y2-y1; L2=dx*dx+dy*dy
        t=0 if L2==0 else max(0,min(1,((x-x1)*dx+(y-y1)*dy)/L2))
        return math.hypot(x-(x1+t*dx), y-(y1+t*dy)) <= tol+o['w']/2
    # pad-obj connection
    for i,p in enumerate(pads):
        for j,o in enumerate(objs):
            idx=len(pads)+j
            # quick bbox
            xs=[q[0] for q in o['pts']]; ys=[q[1] for q in o['pts']]
            if max(xs)<p['bb'][0]-.3 or min(xs)>p['bb'][2]+.3 or max(ys)<p['bb'][1]-.3 or min(ys)>p['bb'][3]+.3: continue
            # if any endpoint inside bbox or near
            if any(pt_in_bb(x,y,p['bb'] if o['kind']!='via' else (p['bb'][0]-.25,p['bb'][1]-.25,p['bb'][2]+.25,p['bb'][3]+.25)) for x,y in o['pts']) or near_seg(p['x'],p['y'],o,0.2):
                uni(i,idx)
    # pad-pad: if PTH maybe through? Only same net, ignore unless overlapping
    # obj-obj endpoint proximity per layer (via connects both)
    for i in range(len(objs)):
        oi=objs[i]; idx=len(pads)+i
        for j in range(i+1,len(objs)):
            oj=objs[j]; jdx=len(pads)+j
            if oi['layer']!='V' and oj['layer']!='V' and oi['layer']!=oj['layer']: continue
            # endpoint prox
            ok=False
            for x,y in oi['pts']:
                for x2,y2 in oj['pts']:
                    if math.hypot(x-x2,y-y2) <= 0.02+max(oi.get('w',.15),oj.get('w',.15))/2: ok=True
                if oj['kind']=='via' and math.hypot(x-oj['x'],y-oj['y'])<=0.01+max(oi.get('w',.15)/2,0.25): ok=True
                if oi['kind']=='via' and math.hypot(x2-x,y2-y)<=0.01+max(oj.get('w',.15)/2,0.25): ok=True
            if ok: uni(idx,jdx)
    comp=collections.defaultdict(lambda:{'pads':[],'tr':0,'via':0,'bbox':[999,999,-999,-999],'len':0.0})
    for i,p in enumerate(pads):
        c=comp[find(i)]; c['pads'].append(p['id'])
        c['bbox']=[min(c['bbox'][0],p['x']),min(c['bbox'][1],p['y']),max(c['bbox'][2],p['x']),max(c['bbox'][3],p['y'])]
    for j,o in enumerate(objs):
        c=comp[find(len(pads)+j)]
        if o['kind']=='via': c['via']+=1
        else: c['tr']+=1; c['len']+=math.hypot(o['pts'][1][0]-o['pts'][0][0],o['pts'][1][1]-o['pts'][0][1])
        for x,y in o['pts']:
            c['bbox']=[min(c['bbox'][0],x),min(c['bbox'][1],y),max(c['bbox'][2],x),max(c['bbox'][3],y)]
    cs=sorted(comp.values(), key=lambda c:(-len(c['pads']), -c['tr']))
    print(f"\n=== {net} pads={len(pads)} objs={len(objs)} islands={len(cs)} ===")
    for k,c in enumerate(cs):
        if len(c['pads'])==0 and c['tr']<3: continue
        print(f"  [{k}] pads={c['pads']} tr={c['tr']} via={c['via']} len={c['len']:.1f} bbox={[round(v,1) for v in c['bbox']]}")
