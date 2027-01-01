import pcbnew
PATH='/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'
b=pcbnew.LoadBoard(PATH); mm=pcbnew.ToMM
def pts(t):
 s=t.GetStart(); e=t.GetEnd(); sx,sy,ex,ey=mm(s.x),mm(s.y),mm(e.x),mm(e.y)
 return sx,sy,ex,ey,((sx-ex)**2+(sy-ey)**2)**0.5
rem=[]
for t in list(b.GetTracks()):
 if isinstance(t,pcbnew.PCB_VIA): continue
 sx,sy,ex,ey,L=pts(t); x0,x1=min(sx,ex),max(sx,ex); y0,y1=min(sy,ey),max(sy,ey); n=t.GetNetname()
 if n=='3V3_MCU' and t.GetLayer()==pcbnew.F_Cu and L>0.4 and x0>=43.3 and x1<=47.65 and y0>=68.6 and y1<=73.1:
  rem.append((t,'3V3 branch'))
 elif n=='OVLO_5V' and t.GetLayer()==pcbnew.B_Cu and x0>=34.7 and x1<=37.25 and y0>=72.35 and y1<=74.2:
  rem.append((t,'OVLO detour'))
 elif n=='CM0_3V3' and t.GetLayer()==pcbnew.B_Cu and x0>=41.2 and x1<=43.72 and y0>=72.7 and y1<=74.96:
  rem.append((t,'CM0 NPTH cross'))
 elif n=='STROBE_SENSOR' and t.GetLayer()==pcbnew.B_Cu and L>20 and abs(y0-76.15)<0.1 and abs(y1-76.15)<0.1:
  rem.append((t,'STROBE long'))
print('removing',len(rem))
for t,why in rem: b.Remove(t)
filler=pcbnew.ZONE_FILLER(b); filler.Fill(b.Zones()); b.Save(PATH)
