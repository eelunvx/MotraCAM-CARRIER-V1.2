import pcbnew
mm=pcbnew.ToMM; FM=pcbnew.FromMM
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
old=b.FindFootprintByReference('J1')
nets={p.GetNumber():p.GetNet() for p in old.Pads()}
b.Remove(old)
fp=pcbnew.FootprintLoad('/usr/share/kicad/footprints/Connector_FFC-FPC.pretty','Molex_200528-0150_1x15-1MP_P1.00mm_Horizontal')
fp.SetFPID(pcbnew.LIB_ID('Connector_FFC-FPC','Molex_200528-0150_1x15-1MP_P1.00mm_Horizontal'))
fp.SetReference('J1'); fp.SetValue('LT9281_FPC15_1.0mm_CANDIDATE')
fp.SetPosition(pcbnew.VECTOR2I(FM(2.4),FM(21.6))); fp.SetOrientationDegrees(90)
for p in fp.Pads():
 n=p.GetNumber()
 if n in nets and nets[n].GetNetCode()>0: p.SetNet(nets[n])
b.Add(fp)
# print pads and nearby footprints
for p in fp.Pads():
 q=p.GetPosition(); bb=p.GetBoundingBox(); print('pad',p.GetNumber(),p.GetNetname(),'pos',round(mm(q.x),2),round(mm(q.y),2),'bbox',round(mm(bb.GetX()),2),round(mm(bb.GetY()),2),round(mm(bb.GetX()+bb.GetWidth()),2),round(mm(bb.GetY()+bb.GetHeight()),2))
print('near footprints:')
for f in b.GetFootprints():
 if f.GetReference()=='J1': continue
 q=f.GetPosition()
 if 0<=mm(q.x)<=14 and 0<=mm(q.y)<=38: print(' ',f.GetReference(),round(mm(q.x),1),round(mm(q.y),1),'layer',f.GetLayerName())
pcbnew.SaveBoard('/work/audit/_stage74_j1_candidate.kicad_pcb',b)
