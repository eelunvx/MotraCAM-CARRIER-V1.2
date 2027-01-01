import pcbnew,sys
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
def at(x,y):
 p=pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y)); h=[]
 for z in b.Zones():
  if z.GetIsRuleArea(): continue
  try:
   if z.HitTest(p,True): h.append(z.GetNetname()+':'+str(z.GetArea()/1e12)[:5])
  except: pass
 return ','.join(h) or '-'
for line in sys.stdin:
 if not line.strip(): continue
 x,y=map(float,line.split()[:2]); print(f"({x:5.1f},{y:5.1f}) {at(x,y)}")
