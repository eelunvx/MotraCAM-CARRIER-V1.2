import pcbnew,csv,json,os
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'
b=pcbnew.LoadBoard(P); mm=pcbnew.ToMM
out='/work/output/review_v12_opt2'
rows=[]; pins=[]; outside=[]
for f in b.GetFootprints():
    pos=f.GetPosition(); bb=f.GetBoundingBox(False,False)
    x,y=mm(pos.x),mm(pos.y); l,t,r,bo=mm(bb.GetLeft()),mm(bb.GetTop()),mm(bb.GetRight()),mm(bb.GetBottom())
    rows.append([f.GetReference(),f.GetValue(),f.GetFPIDAsString(),round(x,2),round(y,2),round(mm(f.GetOrientationDegrees()),1),f.GetLayerName(),round(l,2),round(t,2),round(r,2),round(bo,2)])
    if l<0 or t<0 or r>90 or bo>80: outside.append((f.GetReference(),round(l,2),round(t,2),round(r,2),round(bo,2)))
    for p in f.Pads():
        pins.append([f.GetReference(),f.GetValue(),p.GetNumber(),p.GetNetname(),round(mm(p.GetPosition().x),2),round(mm(p.GetPosition().y),2)])
with open(out+'/positions_all.csv','w',newline='',encoding='utf-8-sig') as fp:
    w=csv.writer(fp); w.writerow(['Ref','Value','Footprint','X_mm','Y_mm','Rot_deg','Layer','BBox_Left','BBox_Top','BBox_Right','BBox_Bottom']); w.writerows(sorted(rows))
with open(out+'/pin_netlist.csv','w',newline='',encoding='utf-8-sig') as fp:
    w=csv.writer(fp); w.writerow(['Ref','Value','Pad','Net','Pad_X_mm','Pad_Y_mm']); w.writerows(pins)
print('footprints',len(rows),'pins',len(pins),'tracks',len(list(b.GetTracks())),'vias',sum(1 for x in b.GetTracks() if isinstance(x,pcbnew.PCB_VIA)),'zones',len(list(b.Zones())))
print('layers', sorted(set(x[6] for x in rows)))
print('outside bbox (incl connector mechanical overhang):',outside)
for r in ['H1','H2','H3','H4','J1','J2','J3','J4','J5','J6','U6','U7','U1','L1','D3','U3','U2','U4','U14','U8','U10','U15','U9','U11','U12','U13','C29','C30','C37']:
    a=[x for x in rows if x[0]==r][0]
    print(r, a[1], a[3],a[4],'rot',a[5],'bbox',a[7:11])
