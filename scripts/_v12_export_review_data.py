import sys, os, csv, json; sys.path.insert(0,'/work/scripts'); import pcbnew
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'; OUT='/work/output/review_v12_routed'
b=pcbnew.LoadBoard(P); mm=pcbnew.ToMM
rows=[]
for fp in b.GetFootprints():
 pos=fp.GetPosition(); bb=fp.GetBoundingBox(); ref=fp.GetReference(); val=fp.GetValue(); fpid=fp.GetFPIDAsString()
 x=mm(pos.x); y=mm(pos.y); rot=round(fp.GetOrientationDegrees(),2)
 rows.append([ref,val,fpid,round(x,2),round(y,2),rot,fp.GetLayerName(),round(mm(bb.GetLeft()),2),round(mm(bb.GetTop()),2),round(mm(bb.GetRight()),2),round(mm(bb.GetBottom()),2)])
rows.sort(key=lambda r:r[0])
with open(os.path.join(OUT,'positions_all.csv'),'w',newline='',encoding='utf-8-sig') as f:
 w=csv.writer(f); w.writerow(['Ref','Value','Footprint','X_mm','Y_mm','Rot_deg','Layer','BBox_Left','BBox_Top','BBox_Right','BBox_Bottom']); w.writerows(rows)
pins=[]
for fp in b.GetFootprints():
 ref=fp.GetReference(); val=fp.GetValue()
 for p in fp.Pads():
  pos=p.GetPosition(); pins.append([ref,val,p.GetNumber(),p.GetNetname(),round(mm(pos.x),2),round(mm(pos.y),2)])
pins.sort(key=lambda r:(r[0],r[2]))
with open(os.path.join(OUT,'pin_netlist.csv'),'w',newline='',encoding='utf-8-sig') as f:
 w=csv.writer(f); w.writerow(['Ref','Value','Pad','Net','Pad_X_mm','Pad_Y_mm']); w.writerows(pins)
with open('/work/output/review_v12_opt6/positions_final_xy.json') as f: prev=json.load(f)
# preserve final xy json baseline of component positions (same as opt6)
json.dump(prev,open(os.path.join(OUT,'positions_final_xy.json'),'w'),ensure_ascii=False,indent=1)
print('exported',len(rows),'footprints',len(pins),'pads')
