import pcbnew,json
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
fps=list(b.GetFootprints())
holes=[f.GetReference() for f in fps if f.GetReference().startswith('H')]
placed=[f.GetReference() for f in fps if not f.GetReference().startswith('H')]
bs={}
for f in fps:
 bb=f.GetBoundingBox(False,False); bs[f.GetReference()]=[pcbnew.ToMM(bb.GetLeft()),pcbnew.ToMM(bb.GetTop()),pcbnew.ToMM(bb.GetRight()),pcbnew.ToMM(bb.GetBottom())]
def ov(a,o): return not (a[2]<=o[0] or a[0]>=o[2] or a[3]<=o[1] or a[1]>=o[3])
refs=list(bs); bad=[]
for i in range(len(refs)):
 for j in range(i+1,len(refs)):
  if ov(bs[refs[i]],bs[refs[j]]): bad.append([refs[i],refs[j]])
out=[r for r,x in bs.items() if x[0]<-0.01 or x[1]<-0.01 or x[2]>80.01 or x[3]>80.01]
json.dump({'board_outline_mm':[80,80],'thickness_mm':1.6,'copper_layers':b.GetCopperLayerCount(),'stackup':'JLC04161H-3313 (F.Cu 0.035 / PP 0.0994 / In1 GND 0.0152 / Core 1.265 / In2 PWR 0.0152 / PP 0.0994 / B.Cu 0.035)','placed_components':len(placed),'placed_count':len(placed),'total_footprints_including_holes':len(fps),'mounting_holes':sorted(holes),'net_count':len(b.GetNetInfo().NetsByNetcode())-1,'tracks':len(list(b.GetTracks())),'zones':len(list(b.Zones())),'bbox_overlaps':bad,'outside_or_overhang':{r:[round(v,2) for v in bs[r]] for r in out},'note':'All 138 netlist components placed on F.Cu; J1/J6 PENDING placeholder; passives placement is zone-packed draft, not final routing-optimized; no tracks/zones/DRC'},open('/work/audit/pcb-floorplan-metrics.json','w'),indent=2,ensure_ascii=False)
print('metrics written',len(placed),'components',len(fps),'overlaps',len(bad))
