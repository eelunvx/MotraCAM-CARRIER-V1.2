import pcbnew, math
PATH='/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'
b=pcbnew.LoadBoard(PATH); mm=pcbnew.ToMM
# --- move J2: reverse 180 deg, keep flush at bottom edge ---
fp=b.FindFootprintByReference('J2')
fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(40.0),pcbnew.FromMM(75.85)))
fp.SetOrientationDegrees(0)
print('J2 moved',mm(fp.GetPosition().x),mm(fp.GetPosition().y),fp.GetOrientationDegrees())
def net_code(n): return b.FindNet(n).GetNetCode()
def seg_pts(t):
 s=t.GetStart(); e=t.GetEnd(); return mm(s.x),mm(s.y),mm(e.x),mm(e.y)
remove_ids=[]
def mark(t, why):
 if t.m_Uuid.AsString() not in [x[0].m_Uuid.AsString() for x in remove_ids]:
  remove_ids.append((t,why))
for t in list(b.GetTracks()):
 if isinstance(t,pcbnew.PCB_VIA):
  p=t.GetPosition(); px,py=mm(p.x),mm(p.y)
  n=t.GetNetname()
  if n=='PG_5V' and abs(px-38.6)<0.02 and abs(py-70.15)<0.02: mark(t,'PG via conflict')
  if n=='ILM_5V' and abs(py-72.2)<0.05 and (abs(px-38.5)<0.05 or abs(px-41.35)<0.05): mark(t,'ILM via conflict')
  if n=='CHASSIS_GND' and 27.0<=px<=45.0 and 73.0<=py<=78.5: mark(t,'J2 chassis cluster')
  continue
 x0,y0,x1,y1=seg_pts(t); n=t.GetNetname(); L=t.GetLayer()
 if n=='LED_A' and L==pcbnew.F_Cu and min(x0,x1)>=27.4 and min(y0,y1)>=70.0:
  mark(t,'LED_A branch')
 elif n=='SHUTTER_SENSOR' and L==pcbnew.F_Cu and 42.0<=min(x0,x1) and max(x0,x1)<=46.5 and min(y0,y1)>=67.0:
  mark(t,'SHUTTER branch')
 elif n=='ILM_5V':
  if L==pcbnew.F_Cu and abs(y0-72.2)<0.05 and abs(y1-72.2)<0.05 and 38.0<=min(x0,x1)<=38.6 and 41.3<=max(x0,x1)<=41.4:
   mark(t,'ILM F link')
  elif L==pcbnew.B_Cu and 37.9<=min(x0,x1) and max(x0,x1)<=38.55 and 69.4<=min(y0,y1) and max(y0,y1)<=72.3:
   mark(t,'ILM B left stub')
  elif L==pcbnew.B_Cu and 41.3<=min(x0,x1) and max(x0,x1)<=45.6 and 66.9<=min(y0,y1) and max(y0,y1)<=72.3:
   mark(t,'ILM B right loop')
 elif n=='PG_5V':
  if L==pcbnew.F_Cu and ( (abs(y0-70.15)<0.05 and abs(y1-70.15)<0.05 and 38.5<=min(x0,x1) and max(x0,x1)<=40.8) or (abs(x0-40.75)<0.05 and abs(x1-40.75)<0.05 and min(y0,y1)>=66.8) or (abs(y0-70.15)<0.05 and abs(y1-70.15)<0.05 and 38.5<=min(x0,x1) and max(x0,x1)<=40.8)):
   mark(t,'PG F branch')
  elif L==pcbnew.F_Cu and abs(x0-40.75)<0.05 and abs(x1-40.75)<0.05 and min(y0,y1)>=66.8:
   mark(t,'PG F vert')
  elif L==pcbnew.F_Cu and abs(y0-66.9)<0.06 and abs(x1-40.78)<0.06 and abs(y1-66.45)<0.06:
   mark(t,'PG F R18 stub')
  elif L==pcbnew.B_Cu and abs(x0-38.6)<0.05 and abs(x1-38.6)<0.05 and min(y0,y1)>=68.4 and max(y0,y1)<=70.2:
   mark(t,'PG B vert')
  elif L==pcbnew.B_Cu and abs(y0-68.45)<0.05 and abs(y1-68.45)<0.05 and 37.8<=min(x0,x1) and max(x0,x1)<=38.65:
   mark(t,'PG B horiz')
 elif n in ('USB_CC1','USB_CC2'):
  mark(t,'old J2 '+n)
 elif n in ('USB_DP','USB_DN') and L==pcbnew.F_Cu and min(y0,y1)>70.0:
  mark(t,'old J2 '+n+' F stub')
 elif n=='CHASSIS_GND' and L is not None and 27.0<=min(x0,x1) and max(x0,x1)<=45.0 and 73.0<=min(y0,y1) and max(y0,y1)<=78.5:
  mark(t,'J2 chassis cluster')
# special PG R18 stub segment is diagonal 40.75,66.9 ->40.78,66.45 ; handled by explicit check
print('removing',len(remove_ids))
for t,why in remove_ids:
 b.Remove(t)
# fill zones
filler=pcbnew.ZONE_FILLER(b); filler.Fill(b.Zones())
b.Save(PATH)
print('saved')
