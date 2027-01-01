import pcbnew, collections
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
fp=b.FindFootprintByReference('J2')
print('fp pos', pcbnew.ToMM(fp.GetPosition().x), pcbnew.ToMM(fp.GetPosition().y), 'rot', fp.GetOrientationDegrees())
nets=collections.defaultdict(list)
for p in fp.Pads():
    pos=p.GetPosition(); bb=p.GetBoundingBox()
    # absolute pad bbox using GetStdmask? p.GetBoundingBox absolute already
    print('PAD',repr(p.GetNumber()),'attr',p.GetAttribute(),'net',p.GetNetname(),'pos',round(pcbnew.ToMM(pos.x),3),round(pcbnew.ToMM(pos.y),3),'size',round(pcbnew.ToMM(p.GetSize().x),3),round(pcbnew.ToMM(p.GetSize().y),3),'drill',round(pcbnew.ToMM(p.GetDrillSize().x),3),round(pcbnew.ToMM(p.GetDrillSize().y),3),'layers',p.GetLayerSet().FmtHex()[:20])
    nets[p.GetNetname()].append((p.GetNetCode(),p.GetNumber()))
print('NETS')
for n,v in nets.items():
    nc=v[0][0]; tracks=[t for t in b.GetTracks() if t.GetNetCode()==nc]
    vias=[t for t in tracks if isinstance(t,pcbnew.PCB_VIA)]
    segs=[t for t in tracks if not isinstance(t,pcbnew.PCB_VIA)]
    xs=[];ys=[]
    for t in tracks:
        bb=t.GetBoundingBox(); xs += [pcbnew.ToMM(bb.GetX()),pcbnew.ToMM(bb.GetX()+bb.GetWidth())]; ys += [pcbnew.ToMM(bb.GetY()),pcbnew.ToMM(bb.GetY()+bb.GetHeight())]
    znames=[z.GetNetname() for z in b.Zones() if z.GetNetCode()==nc]
    print(f'{n:20s} code={nc} pads={[x[1] for x in v]} segs={len(segs)} vias={len(vias)} len={sum(pcbnew.ToMM(t.GetLength()) for t in segs if hasattr(t,"GetLength")):.2f} bbox=({min(xs):.2f},{min(ys):.2f})-({max(xs):.2f},{max(ys):.2f})' if tracks else f'{n} code={nc} pads={[x[1] for x in v]} no tracks zones={znames}')
print('ZONES')
for z in b.Zones():
    print(z.GetNetname(), z.GetLayerName() if hasattr(z,'GetLayerName') else z.GetLayer(), 'pri', z.GetAssignedPriority(), 'rule', z.GetIsRuleArea(), 'area', round(z.GetArea()/1e12,2), 'bbox?')
