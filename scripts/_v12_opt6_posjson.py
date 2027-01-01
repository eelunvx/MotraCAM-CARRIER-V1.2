import pcbnew,json
b=pcbnew.LoadBoard('/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb');mm=pcbnew.ToMM
out={}
for f in b.GetFootprints():
 out[f.GetReference()]=[round(mm(f.GetPosition().x),3),round(mm(f.GetPosition().y),3),round(f.GetOrientationDegrees(),1)]
json.dump(out,open('/work/audit/v12_opt6_positions.json','w'),indent=1)
json.dump({k:[v[0],v[1]] for k,v in out.items()},open('/work/output/review_v12_opt6/positions_final_xy.json','w'),indent=1)
print(len(out))
