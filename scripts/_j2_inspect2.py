import pcbnew, collections
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
fp=b.FindFootprintByReference('J2')
nets={p.GetNetCode():p.GetNetname() for p in fp.Pads() if p.GetNetCode()>0}
print('ZONES')
for z in b.Zones():
    print(z.GetNetname(), pcbnew.LayerName(z.GetLayer()) if hasattr(z,'GetLayer') else '', 'pri', z.GetAssignedPriority(), 'rule', z.GetIsRuleArea(), 'filled', z.IsFilled(), 'bbox', tuple(round(pcbnew.ToMM(v),2) for v in [z.GetBoundingBox().GetX(),z.GetBoundingBox().GetY(),z.GetBoundingBox().GetX()+z.GetBoundingBox().GetWidth(),z.GetBoundingBox().GetY()+z.GetBoundingBox().GetHeight()]))
print('TRACKS near J2 region')
for nc,n in nets.items():
    print('==',n)
    for t in b.GetTracks():
        if t.GetNetCode()!=nc: continue
        bb=t.GetBoundingBox(); x0=pcbnew.ToMM(bb.GetX()); y0=pcbnew.ToMM(bb.GetY()); x1=x0+pcbnew.ToMM(bb.GetWidth()); y1=y0+pcbnew.ToMM(bb.GetHeight())
        if x1>=30 and x0<=50 and y1>=64 and y0<=80:
            if isinstance(t,pcbnew.PCB_VIA):
                p=t.GetPosition(); print(' VIA',round(pcbnew.ToMM(p.x),3),round(pcbnew.ToMM(p.y),3),'d',round(pcbnew.ToMM(t.GetWidth()),2),'drill',round(pcbnew.ToMM(t.GetDrillValue()),2))
            else:
                s=t.GetStart(); e=t.GetEnd(); print(' SEG',t.GetLayer(),round(pcbnew.ToMM(s.x),3),round(pcbnew.ToMM(s.y),3),'->',round(pcbnew.ToMM(e.x),3),round(pcbnew.ToMM(e.y),3),'w',round(pcbnew.ToMM(t.GetWidth()),3))
