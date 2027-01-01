import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
print('copper_layers',b.GetCopperLayerCount())
bb=b.GetBoardEdgesBoundingBox();print('edge_bbox_mm',round(mm(bb.GetX()),2),round(mm(bb.GetY()),2),round(mm(bb.GetWidth()),2),round(mm(bb.GetHeight()),2))
fps=list(b.GetFootprints());print('footprints',len(fps))
print('tracks/vias',len(list(b.GetTracks())),'zones',len(list(b.Zones())))
from collections import Counter
layers=Counter()
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA): layers['VIA']+=1
 else: layers[t.GetLayerName()]+=1
print('track_layers',dict(layers))
for ref in ['J1','J6','J5','H1','H2','H3','H4']:
 fp=b.FindFootprintByReference(ref)
 if not fp: print(ref,'MISSING'); continue
 p=fp.GetPosition();print(ref,fp.GetFPID().GetLibItemName(),'pos',round(mm(p.x),2),round(mm(p.y),2),'rot',fp.GetOrientationDegrees(),'pads',len(list(fp.Pads())),'3dmodels',fp.Get3DModels().__len__() if hasattr(fp,'Get3DModels') else 'n/a')
for z in b.Zones():
 if z.GetIsRuleArea(): continue
 print('ZONE',z.GetNetname(),z.GetZoneName(),b.GetLayerName(z.GetLayer()),'clr',round(mm(z.GetLocalClearance()),2),'minwidth',round(mm(z.GetMinThickness()/2),2) if hasattr(z,'GetMinThickness') else '')
print('design_settings netclasses?')
ds=b.GetDesignSettings()
print('min_clearance',round(mm(ds.m_MinClearance),3),'track_min',round(mm(ds.m_TrackMinWidth),3),'via_min',round(mm(ds.m_ViasMinSize),3),'hole_min',round(mm(ds.m_MinThroughDrill),3))
