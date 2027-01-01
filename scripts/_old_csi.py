import pcbnew,math
b=pcbnew.LoadBoard('/work/audit/_stage73_final.kicad_pcb');mm=pcbnew.ToMM
fp=b.FindFootprintByReference('J1')
for num,net in [('14','CSI_D1_N'),('13','CSI_D1_P'),('11','CSI_D2_N')]:
 p=fp.FindPadByNumber(num);q=p.GetPosition();print('\n',num,net,'old pad',round(mm(q.x),2),round(mm(q.y),2))
 arr=[]
 for t in b.GetTracks():
  if t.GetNetname()!=net: continue
  if isinstance(t,pcbnew.PCB_VIA):
   qq=t.GetPosition();x,y=mm(qq.x),mm(qq.y)
   if x<12 and 26<y<32: print(' via',round(x,2),round(y,2))
  else:
   s=t.GetStart();e=t.GetEnd();x1,y1,x2,y2=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
   # near old pad or left region
   if min(x1,x2)<9 and max(x1,x2)>2.5 and min(y1,y2)<32 and max(y1,y2)>10:
    arr.append((t.GetLayerName(),round(x1,2),round(y1,2),round(x2,2),round(y2,2)))
 for a in arr[:60]: print(' ',a)
