import pcbnew
P='/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'; b=pcbnew.LoadBoard(P); mm=pcbnew.ToMM
targets_via=[('LED_A',27.50,70.15),('LED_A',45.40,76.80),('PG_5V',37.85,68.45),('SHUTTER_SENSOR',46.05,77.30),('SHUTTER_SENSOR',42.30,67.65),('USB_DP',38.60,74.80),('USB_DP',40.40,74.80)]
targets_trk=[('CHASSIS_GND',45.15,72.65),('CM0_3V3',43.60,74.85)]
rem=[]
for t in list(b.GetTracks()):
 n=t.GetNetname()
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition(); x,y=mm(q.x),mm(q.y)
  for nn,tx,ty in targets_via:
   if n==nn and abs(x-tx)<0.05 and abs(y-ty)<0.05: rem.append((t,'via')); break
 else:
  s=t.GetStart(); e=t.GetEnd(); sx,sy,ex,ey=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
  cx,cy=(sx+ex)/2,(sy+ey)/2
  for nn,tx,ty in targets_trk:
   if n==nn and abs(cx-tx)<0.2 and abs(cy-ty)<0.2: rem.append((t,'trk')); break
print('remove',len(rem))
for t,k in rem: b.Remove(t)
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones()); b.Save(P)
