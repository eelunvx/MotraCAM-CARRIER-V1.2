import pcbnew,json
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); mm=pcbnew.ToMM
seg=via=0; L=0
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA): via+=1
 else:
  seg+=1; L+=mm(t.GetLength())
refs=0
for fp in b.GetFootprints():
 if fp.Reference().IsVisible(): refs+=1
# via in pad
padhit=0
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA):
  p=t.GetPosition()
  for fp in b.GetFootprints():
   if fp.GetReference()=='J2' or True:
    for pd in fp.Pads():
     if pd.GetNetCode()==t.GetNetCode() and pd.HitTest(p): padhit+=1; break
drc=json.load(open('/work/audit/drc-stage73.json'))
out={
 'segments':seg,'vias':via,'track_length_mm':round(L,2),'zones':len(b.Zones()),
 'drc_violations':len(drc['violations']),
 'drc_violation_types':{},
 'unconnected_items':len(drc['unconnected_items']),
 'unconnected_note':'GND 11 (baseline 9 +2 铺铜孤岛); USB_VBUS 2 与 stage72 相同; rest unchanged',
 'visible_reference_fields':refs,'via_in_pad_count':padhit,
}
for v in drc['violations']: out['drc_violation_types'][v['type']]=out['drc_violation_types'].get(v['type'],0)+1
open('/work/audit/pcb-routing-stage73-metrics.json','w').write(json.dumps(out,ensure_ascii=False,indent=1))
print(out)
