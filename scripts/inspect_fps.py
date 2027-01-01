import pcbnew
libs={'MotraCAM':'/work/lib/MotraCAM.pretty','Capacitor_SMD':'/usr/share/kicad/footprints/Capacitor_SMD.pretty','Connector_Card':'/usr/share/kicad/footprints/Connector_Card.pretty','Package_SO':'/usr/share/kicad/footprints/Package_SO.pretty','Package_TO_SOT_SMD':'/usr/share/kicad/footprints/Package_TO_SOT_SMD.pretty','TestPoint':'/usr/share/kicad/footprints/TestPoint.pretty'}
items=[('MotraCAM','RJ45_Amphenol_RJHSE5380'),('MotraCAM','USB_C_Receptacle_HRO_TYPE-C-31-M-12'),('MotraCAM','CM0_132_LCC_39x33mm_P1.0mm'),('MotraCAM','PinHeader_1x04_P2.54mm_Vertical'),('Connector_Card','microSD_HC_Hirose_DM3AT-SF-PEJM5'),('Package_SO','SOIC-14_3.9x8.7mm_P1.27mm'),('Package_SO','TSSOP-20_4.4x6.5mm_P0.65mm'),('Package_TO_SOT_SMD','SOT-23-6'),('TestPoint','TestPoint_Pad_D1.0mm')]
for lib,name in items:
 fp=pcbnew.FootprintLoad(libs[lib],name)
 bb=fp.GetBoundingBox()
 print(lib,name,'pads',len(fp.Pads()),'bbox_mm',round(pcbnew.ToMM(bb.GetWidth()),2),round(pcbnew.ToMM(bb.GetHeight()),2),'center',round(pcbnew.ToMM(bb.GetCenter().x),2),round(pcbnew.ToMM(bb.GetCenter().y),2))
 # pads extents
 xs=[pcbnew.ToMM(p.GetPosition().x) for p in fp.Pads()]; ys=[pcbnew.ToMM(p.GetPosition().y) for p in fp.Pads()]
 if xs: print('  pad_x',min(xs),max(xs),'pad_y',min(ys),max(ys))
