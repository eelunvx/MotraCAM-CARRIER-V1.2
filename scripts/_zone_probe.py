import pcbnew,sys,math
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
pts=[(32.98,64.055),(36.88,65.955),(35.0,66.6),(57.93,18.16),(46.68,20.75),(58.775,62),(60.58,59.355),(63.1375,46.05),(29.13,64.055),(75.68,43.855),(73.1375,46.05)]
for x,y in pts:
 hit=[]
 p=pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
 for z in b.Zones():
  if z.GetIsRuleArea(): continue
  try:
   if z.HitTest(p, True): hit.append((z.GetNetname(), z.GetLayer(), z.GetZoneName() if hasattr(z,'GetZoneName') else ''))
  except Exception as e: hit.append(('ERR',str(e)))
 print((round(x,2),round(y,2)), 'In2 zones:', hit)
print('--- 5V_BUCK vias ---')
for t in b.GetTracks():
 if t.GetNetname()=='5V_BUCK' and isinstance(t,pcbnew.PCB_VIA):
  p=t.GetPosition(); print(round(mm(p.x),2),round(mm(p.y),2),'d',round(mm(t.GetWidth()),2))
print('--- all vias near R7/R14 ---')
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA):
  p=t.GetPosition(); x,y=mm(p.x),mm(p.y)
  if 30<x<40 and 60<y<68: print(t.GetNetname(),round(x,2),round(y,2),'d',round(mm(t.GetWidth()),2),'drill',round(mm(t.GetDrill()),2))
