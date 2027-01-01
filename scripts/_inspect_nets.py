import pcbnew, collections, json, math
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); mm=pcbnew.ToMM
j=json.load(open('/work/audit/drc-step78a.json'))
# map unconnected nets using description parse: Pad/Zone/Track [NET]
un=collections.defaultdict(list)
for u in j.get('unconnected_items',[]):
    net='?'
    for it in u.get('items',[]):
        d=it.get('description','')
        if '[' in d and ']' in d:
            net=d.split('[',1)[1].split(']',1)[0]; break
    un[net].append(u.get('description',''))
nets=collections.defaultdict(lambda: {'pads':0,'tr':0,'via':0,'len':0.0,'F':0.0,'B':0.0,'w':set(),'bbox':[999,999,-999,-999]})
for fp in b.GetFootprints():
    for p in fp.Pads():
        n=p.GetNetname()
        if not n: continue
        rec=nets[n]; rec['pads']+=1
        x=mm(p.GetPosition().x); y=mm(p.GetPosition().y)
        rec['bbox']=[min(rec['bbox'][0],x),min(rec['bbox'][1],y),max(rec['bbox'][2],x),max(rec['bbox'][3],y)]
for t in b.GetTracks():
    n=t.GetNetname()
    if not n: continue
    rec=nets[n]
    if isinstance(t,pcbnew.PCB_VIA):
        rec['via']+=1
    else:
        rec['tr']+=1; L=mm(t.GetLength()); rec['len']+=L
        rec['F' if t.GetLayer()==pcbnew.F_Cu else 'B']+=L
        rec['w'].add(round(mm(t.GetWidth()),3))
        for q in (t.GetStart(),t.GetEnd()):
            x=mm(q.x); y=mm(q.y)
            rec['bbox']=[min(rec['bbox'][0],x),min(rec['bbox'][1],y),max(rec['bbox'][2],x),max(rec['bbox'][3],y)]
print('UNCONN by net:')
for n,us in sorted(un.items(), key=lambda kv:-len(kv[1])):
    r=nets[n]
    print(f"{n:18s} unc={len(us):2d} pads={r['pads']:2d} tr={r['tr']:3d} via={r['via']:2d} len={r['len']:6.1f} F={r['F']:5.1f} B={r['B']:5.1f} w={sorted(r['w'])} bbox={[round(v,1) for v in r['bbox']]}")
print('TOTAL nets',len(nets),'un nets',len(un))
