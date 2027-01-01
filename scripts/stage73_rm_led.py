import pcbnew
P='/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'
b=pcbnew.LoadBoard(P); mm=pcbnew.ToMM
rem=[]
for t in list(b.GetTracks()):
 if t.GetNetname()!='LED_A': continue
 if isinstance(t,pcbnew.PCB_VIA):
  p=t.GetPosition(); x,y=mm(p.x),mm(p.y)
  if 38<=x<=44 and 70<=y<=75 and not (abs(x-27.5)<0.1 or abs(x-45.4)<0.1): rem.append((t,'new via'))
 else:
  s=t.GetStart(); e=t.GetEnd(); sx,sy,ex,ey=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
  # remove all F tracks in region except old ones left of27.4
  if t.GetLayer()==pcbnew.F_Cu and min(sx,ex)>=27.4 and 69.5<=min(sy,ey) and max(sy,ey)<=79.0:
   rem.append((t,'new F'))
  elif t.GetLayer()==pcbnew.B_Cu and 38.0<=min(sx,ex) and max(sx,ex)<=39.0 and 70.0<=min(sy,ey) and max(sy,ey)<=74.0:
   rem.append((t,'new B'))
print('rem',len(rem))
for t,w in rem: b.Remove(t)
b.Save(P)
