import pcbnew,json,sys
b=pcbnew.LoadBoard(sys.argv[1]); out=sys.argv[2]
d=[]
for t in b.GetTracks():
 n=t.GetNetname()
 if isinstance(t,pcbnew.PCB_VIA):
  p=t.GetPosition(); d.append({'net':n,'via':1,'x':p.x,'y':p.y,'w':t.GetWidth(pcbnew.F_Cu),'drill':t.GetDrillValue(),'l1':t.TopLayer(),'l2':t.BottomLayer()})
 else:
  s=t.GetStart(); e=t.GetEnd(); d.append({'net':n,'via':0,'x1':s.x,'y1':s.y,'x2':e.x,'y2':e.y,'w':t.GetWidth(),'layer':t.GetLayer()})
json.dump(d,open(out,'w'))
