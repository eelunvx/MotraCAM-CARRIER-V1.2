import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
for net in ['SHUTTER_SENSOR','ILM_5V','LED_A','LED_K','STROBE_SENSOR']:
 segs=[t for t in b.GetTracks() if t.GetNetname()==net and not isinstance(t,pcbnew.PCB_VIA)]
 vias=[t for t in b.GetTracks() if t.GetNetname()==net and isinstance(t,pcbnew.PCB_VIA)]
 if not segs: print(net,'none');continue
 L=sum(mm(t.GetLength()) for t in segs)
 xs=[];ys=[]
 for t in segs:
  for p in (t.GetStart(),t.GetEnd()): xs.append(mm(p.x));ys.append(mm(p.y))
 print('\n',net,'len',round(L,1),'segs',len(segs),'vias',len(vias),'bbox',round(min(xs),1),round(min(ys),1),round(max(xs),1),round(max(ys),1))
 # longest 5 segments
 for t in sorted(segs,key=lambda t:-t.GetLength())[:6]:
  s=t.GetStart();e=t.GetEnd();print(' ',t.GetLayerName(),round(mm(s.x),1),round(mm(s.y),1),'->',round(mm(e.x),1),round(mm(e.y),1),'L',round(mm(t.GetLength()),1),'w',round(mm(t.GetWidth()),2))
