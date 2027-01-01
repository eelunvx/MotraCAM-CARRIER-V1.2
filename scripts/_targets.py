import pcbnew,math
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
def near(ref,num):
 fp=b.FindFootprintByReference(ref); p=fp.FindPadByNumber(num); q=p.GetPosition(); x,y=mm(q.x),mm(q.y); net=p.GetNetname()
 print('\n',ref+'.'+num,net,round(x,2),round(y,2))
 arr=[]
 for t in b.GetTracks():
  if t.GetNetname()!=net: continue
  if isinstance(t,pcbnew.PCB_VIA): q2=t.GetPosition(); arr.append((math.hypot(mm(q2.x)-x,mm(q2.y)-y),'V',round(mm(q2.x),2),round(mm(q2.y),2)))
  else:
   for q2 in (t.GetStart(),t.GetEnd()):
    d=math.hypot(mm(q2.x)-x,mm(q2.y)-y)
    if d<15: arr.append((d,'E',round(mm(q2.x),2),round(mm(q2.y),2),t.GetLayerName(),round(mm(t.GetLength()),2)))
 for a in sorted(arr)[:8]: print(' ',a)
for ref,num in [('J1','1'),('J1','2'),('J1','3'),('J1','7'),('J1','8'),('J1','10'),('J1','11'),('J1','13'),('J1','14'),('TP10','1'),('TP30','1'),('TP31','1')]: near(ref,num)
