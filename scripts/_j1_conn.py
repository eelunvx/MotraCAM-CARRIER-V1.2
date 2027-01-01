import pcbnew,json
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); mm=pcbnew.ToMM
fp=b.FindFootprintByReference('J1')
# collect track endpoints near pads
for p in fp.Pads():
 pos=p.GetPosition(); x,y=mm(pos.x),mm(pos.y); hits=[]
 for t in b.GetTracks():
  if isinstance(t,pcbnew.PCB_VIA):
   q=t.GetPosition(); tx,ty=mm(q.x),mm(q.y)
   if abs(tx-x)<0.6 and abs(ty-y)<0.6: hits.append('V:'+t.GetNetname())
  else:
   s=t.GetStart(); e=t.GetEnd(); sx,sy,ex,ey=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
   if (abs(sx-x)<0.45 and abs(sy-y)<0.45) or (abs(ex-x)<0.45 and abs(ey-y)<0.45): hits.append(('F:' if t.GetLayer()==0 else 'B:')+t.GetNetname())
 print(p.GetNumber(),p.GetNetname(),round(x,2),round(y,2),hits)
d=json.load(open('audit/drc-stage73-wip5.json'))
print('UNCONN with J1:')
for u in d['unconnected_items']:
 s=' | '.join(x['description'] for x in u['items'])
 if 'J1' in s: print(s[:160])
