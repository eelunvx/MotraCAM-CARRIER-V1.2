import pcbnew, collections
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
mm=pcbnew.ToMM
# all pads on J2 nets
names=['USB_CC1','USB_CC2','USB_DP','USB_DN','USB_VBUS','CHASSIS_GND']
for name in names:
    net=b.FindNet(name); nc=net.GetNetCode()
    print('\n###',name,'code',nc)
    print(' pads:')
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if p.GetNetCode()==nc:
                pos=p.GetPosition(); print('  ',fp.GetReference(),p.GetNumber(),round(mm(pos.x),3),round(mm(pos.y),3), 'attr',p.GetAttribute())
    segs=[t for t in b.GetTracks() if t.GetNetCode()==nc and not isinstance(t,pcbnew.PCB_VIA)]
    vias=[t for t in b.GetTracks() if t.GetNetCode()==nc and isinstance(t,pcbnew.PCB_VIA)]
    print(' nseg',len(segs),'nvia',len(vias))
    # print non-tiny segs or all for CC, chassis bottom
    if name in ('USB_CC1','USB_CC2'):
        for t in segs:
            s=t.GetStart(); e=t.GetEnd(); print('  S',t.GetLayer(),round(mm(s.x),3),round(mm(s.y),3),'->',round(mm(e.x),3),round(mm(e.y),3),'w',round(mm(t.GetWidth()),3))
    elif name=='CHASSIS_GND':
        for t in segs:
            s=t.GetStart(); e=t.GetEnd();
            if max(mm(s.x),mm(e.x))>30 and max(mm(s.y),mm(e.y))>66:
                print('  S',t.GetLayer(),round(mm(s.x),3),round(mm(s.y),3),'->',round(mm(e.x),3),round(mm(e.y),3),'w',round(mm(t.GetWidth()),3))
        for v in vias:
            p=v.GetPosition();
            if mm(p.x)>30 and mm(p.y)>66: print('  V',round(mm(p.x),3),round(mm(p.y),3),round(mm(v.GetWidth()),2))
    elif name in ('USB_DP','USB_DN'):
        # group segments by layer and approximate x; print vias and segments with min endpoint y >= 70 or length>0.5 or layer F
        for v in vias:
            p=v.GetPosition();
            if mm(p.x)>30 and mm(p.y)>60: print('  V',round(mm(p.x),3),round(mm(p.y),3))
        # summarize segments: separate F.Cu vs B.Cu; print F all; B only if y<72 or len>0.5
        for t in segs:
            s=t.GetStart(); e=t.GetEnd();
            if t.GetLayer()==pcbnew.F_Cu:
                print('  F',round(mm(s.x),3),round(mm(s.y),3),'->',round(mm(e.x),3),round(mm(e.y),3),'w',round(mm(t.GetWidth()),3))
        # B.Cu bounding / endpoints clusters near bottom
        bsegs=[t for t in segs if t.GetLayer()==pcbnew.B_Cu and min(mm(t.GetStart().y),mm(t.GetEnd().y))>68]
        if bsegs:
            xs=[mm(t.GetStart().x) for t in bsegs]+[mm(t.GetEnd().x) for t in bsegs]
            ys=[mm(t.GetStart().y) for t in bsegs]+[mm(t.GetEnd().y) for t in bsegs]
            print('  B bottom segs',len(bsegs),'x',min(xs),max(xs),'y',min(ys),max(ys))
            # print endpoints at y extrema and any with dy 0 > .2
            for t in bsegs:
                s=t.GetStart(); e=t.GetEnd();
                if abs(mm(s.y)-mm(e.y))>0.05 or abs(mm(s.x)-mm(e.x))>0.05 and abs(mm(s.x)-mm(e.x))<0.5:
                    print('   Bx',round(mm(s.x),3),round(mm(s.y),3),'->',round(mm(e.x),3),round(mm(e.y),3))
